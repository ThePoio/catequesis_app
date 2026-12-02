from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_roles
from app.models import CentroCatequesis, LibroGrado, Nino, RolUsuario, Usuario
from app.schemas import NinoOut, NinoUpdate, StaffCenterUpdate, UsuarioOut

router = APIRouter(prefix="/coordinacion", tags=["Coordinación"])


@router.put("/ninos/{nino_id}", response_model=NinoOut)
def update_child(
    nino_id: int,
    payload: NinoUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_roles(RolUsuario.COORDINADOR, RolUsuario.ADMINISTRADOR)),
) -> Nino:
    nino = db.get(Nino, nino_id)
    if not nino:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Niño no encontrado")

    update_data = payload.model_dump(exclude_unset=True)
    if "libro_id" in update_data:
        libro = db.get(LibroGrado, update_data["libro_id"])
        if not libro or not libro.activo:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Libro/Grado inválido")
    if "centro_id" in update_data:
        centro = db.get(CentroCatequesis, update_data["centro_id"])
        if not centro or not centro.activo:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Centro inválido")

    for field, value in update_data.items():
        setattr(nino, field, value)

    db.commit()
    db.refresh(nino)
    return nino


@router.put("/catequistas/{usuario_id}/centro", response_model=UsuarioOut)
def reassign_staff_center(
    usuario_id: int,
    payload: StaffCenterUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_roles(RolUsuario.COORDINADOR, RolUsuario.ADMINISTRADOR)),
) -> Usuario:
    user = db.get(Usuario, usuario_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    if user.rol not in {RolUsuario.CATEQUISTA, RolUsuario.COORDINADOR}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Solo catequistas y coordinadores pueden reasignarse")

    update_data = payload.model_dump(exclude_unset=True)
    if "centro_id" in update_data and update_data["centro_id"] is not None:
        centro = db.get(CentroCatequesis, update_data["centro_id"])
        if not centro or not centro.activo:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Centro inválido")
    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)
    return user
