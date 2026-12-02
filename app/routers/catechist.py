import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import ensure_catechist_center_scope, require_roles
from app.models import CodigoSello, Nino, RolUsuario, Usuario
from app.schemas import CodigoSelloCreate, CodigoSelloOut, NinoOut

router = APIRouter(prefix="/catequista", tags=["Catequista"])


@router.get("/ninos", response_model=list[NinoOut])
def list_center_children(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_roles(RolUsuario.CATEQUISTA)),
) -> list[Nino]:
    if current_user.centro_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El catequista no tiene centro asignado")
    children = db.scalars(select(Nino).where(Nino.centro_id == current_user.centro_id, Nino.activo.is_(True)).order_by(Nino.id))
    return list(children.all())


@router.post("/codigos-sello", response_model=CodigoSelloOut, status_code=status.HTTP_201_CREATED)
def generate_seal_code(
    payload: CodigoSelloCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_roles(RolUsuario.CATEQUISTA)),
) -> CodigoSello:
    if current_user.centro_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El catequista no tiene centro asignado")
    ensure_catechist_center_scope(current_user, current_user.centro_id)

    for _ in range(5):
        raw_code = secrets.token_urlsafe(8).upper().replace("-", "").replace("_", "")
        already_exists = db.scalar(select(CodigoSello).where(CodigoSello.codigo == raw_code))
        if not already_exists:
            code = CodigoSello(
                codigo=raw_code,
                centro_id=current_user.centro_id,
                domingo_fecha=payload.domingo_fecha,
                generado_por_id=current_user.id,
            )
            db.add(code)
            db.commit()
            db.refresh(code)
            return code

    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="No fue posible generar un código único")
