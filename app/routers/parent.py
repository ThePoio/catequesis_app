from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import ensure_parent_child_scope, require_roles
from app.models import CentroCatequesis, CodigoSello, LibroGrado, Nino, RolUsuario, SelloDomingo, Usuario
from app.schemas import (
    CanjearCodigoPayload,
    CentroOut,
    LibroOut,
    NinoCreate,
    NinoOut,
    NinoRegistrationOptions,
    ProfileUpdate,
    SelloDomingoOut,
    UsuarioOut,
)

router = APIRouter(prefix="/padres", tags=["Padres"])


@router.get("/registro-nino", include_in_schema=False)
def child_registration_view() -> FileResponse:
    view_path = Path(__file__).resolve().parents[1] / "views" / "registro_nino.html"
    return FileResponse(view_path, media_type="text/html")


@router.get("/opciones-registro", response_model=NinoRegistrationOptions)
def child_registration_options(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_roles(RolUsuario.PADRE)),
) -> NinoRegistrationOptions:
    centers = db.scalars(
        select(CentroCatequesis)
        .where(CentroCatequesis.activo.is_(True))
        .order_by(CentroCatequesis.nombre)
    ).all()
    books = db.scalars(
        select(LibroGrado)
        .where(LibroGrado.activo.is_(True))
        .order_by(LibroGrado.orden)
    ).all()
    return NinoRegistrationOptions(
        centros=[CentroOut.model_validate(center) for center in centers],
        libros=[LibroOut.model_validate(book) for book in books],
    )


@router.get("/mi-perfil", response_model=UsuarioOut)
def get_my_profile(current_user: Usuario = Depends(require_roles(RolUsuario.PADRE))) -> Usuario:
    return current_user


@router.put("/mi-perfil", response_model=UsuarioOut)
def update_my_profile(
    payload: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_roles(RolUsuario.PADRE)),
) -> Usuario:
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/mis-ninos", response_model=NinoOut, status_code=status.HTTP_201_CREATED)
def register_child(
    payload: NinoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_roles(RolUsuario.PADRE)),
) -> Nino:
    center = db.get(CentroCatequesis, payload.centro_id)
    if not center or not center.activo:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Centro inválido")
    book = db.get(LibroGrado, payload.libro_id)
    if not book or not book.activo:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Libro/Grado inválido")

    child = Nino(
        nombre_completo=payload.nombre_completo,
        fecha_nacimiento=payload.fecha_nacimiento,
        libro_id=payload.libro_id,
        centro_id=payload.centro_id,
        padre_id=current_user.id,
        nombre_padre_1=payload.nombre_padre_1,
        nombre_padre_2=payload.nombre_padre_2,
        domicilio=payload.domicilio,
        telefono_1=payload.telefono_1,
        telefono_2=payload.telefono_2,
        activo=True,
    )
    db.add(child)
    db.commit()
    db.refresh(child)
    return child


@router.get("/mis-ninos", response_model=list[NinoOut])
def list_my_children(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_roles(RolUsuario.PADRE)),
) -> list[Nino]:
    children = db.scalars(select(Nino).where(Nino.padre_id == current_user.id).order_by(Nino.id))
    return list(children.all())


@router.get("/mis-ninos/{nino_id}/tarjeton", response_model=list[SelloDomingoOut])
def get_mass_card(
    nino_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_roles(RolUsuario.PADRE)),
) -> list[SelloDomingo]:
    child = db.get(Nino, nino_id)
    if not child:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Niño no encontrado")
    ensure_parent_child_scope(current_user, child)

    seals = db.scalars(select(SelloDomingo).where(SelloDomingo.nino_id == nino_id).order_by(SelloDomingo.domingo_fecha))
    return list(seals.all())


@router.post("/mis-ninos/{nino_id}/canjear-codigo", response_model=SelloDomingoOut, status_code=status.HTTP_201_CREATED)
def redeem_sunday_code(
    nino_id: int,
    payload: CanjearCodigoPayload,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_roles(RolUsuario.PADRE)),
) -> SelloDomingo:
    child = db.get(Nino, nino_id)
    if not child:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Niño no encontrado")
    ensure_parent_child_scope(current_user, child)
    if not child.activo:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No se puede registrar sello para un niño inactivo")

    code = db.scalar(select(CodigoSello).where(CodigoSello.codigo == payload.codigo))
    if not code:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Código inválido")
    if code.usado:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Este código ya fue utilizado")
    if child.centro_id != code.centro_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="El código no pertenece al centro del niño")

    seal = SelloDomingo(
        nino_id=child.id,
        codigo_id=code.id,
        centro_id=child.centro_id,
        domingo_fecha=code.domingo_fecha,
    )
    code.usado = True
    code.usado_por_nino_id = child.id
    code.usado_en = datetime.utcnow()
    db.add(seal)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede duplicar el sello para el mismo domingo en el mismo niño",
        ) from exc

    db.refresh(seal)
    return seal
