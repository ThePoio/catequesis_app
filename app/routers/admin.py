from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db import get_db
from app.deps import require_roles
from app.models import CentroCatequesis, LibroGrado, RolUsuario, Usuario
from app.schemas import CentroCreate, CentroOut, LibroCreate, LibroOut, UsuarioCreateStaff, UsuarioOut

router = APIRouter(prefix="/admin", tags=["Administración"])


@router.post(
    "/usuarios/staff",
    response_model=UsuarioOut,
    status_code=status.HTTP_201_CREATED,
)
def create_staff_user(
    payload: UsuarioCreateStaff,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_roles(RolUsuario.ADMINISTRADOR)),
) -> Usuario:
    if payload.rol not in {RolUsuario.CATEQUISTA, RolUsuario.COORDINADOR}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Solo se permiten roles CATEQUISTA o COORDINADOR")
    if payload.centro_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El centro_id es obligatorio para catequistas y coordinadores")

    center = db.get(CentroCatequesis, payload.centro_id)
    if not center or not center.activo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Centro de catequesis inválido")

    existing = db.scalar(select(Usuario).where(Usuario.correo == payload.correo.lower()))
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe una cuenta con ese correo")

    user = Usuario(
        nombre_completo=payload.nombre_completo,
        correo=payload.correo.lower(),
        password_hash=hash_password(payload.password),
        rol=payload.rol,
        telefono_principal=payload.telefono_principal,
        telefono_secundario=payload.telefono_secundario,
        domicilio=payload.domicilio,
        centro_id=payload.centro_id,
        activo=payload.activo,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/centros", response_model=CentroOut, status_code=status.HTTP_201_CREATED)
def create_center(
    payload: CentroCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_roles(RolUsuario.ADMINISTRADOR)),
) -> CentroCatequesis:
    center = CentroCatequesis(nombre=payload.nombre, direccion=payload.direccion, activo=payload.activo)
    db.add(center)
    db.commit()
    db.refresh(center)
    return center


@router.get("/centros", response_model=list[CentroOut])
def list_centers(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_roles(RolUsuario.ADMINISTRADOR)),
) -> list[CentroCatequesis]:
    return list(db.scalars(select(CentroCatequesis).order_by(CentroCatequesis.id)).all())


@router.post("/libros", response_model=LibroOut, status_code=status.HTTP_201_CREATED)
def create_book_grade(
    payload: LibroCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_roles(RolUsuario.ADMINISTRADOR)),
) -> LibroGrado:
    book = LibroGrado(nombre=payload.nombre, orden=payload.orden, activo=payload.activo)
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@router.get("/libros", response_model=list[LibroOut])
def list_books(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_roles(RolUsuario.ADMINISTRADOR)),
) -> list[LibroGrado]:
    return list(db.scalars(select(LibroGrado).order_by(LibroGrado.orden)).all())
