from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.db import get_db
from app.deps import get_current_user
from app.models import RolUsuario, Usuario
from app.schemas import PadreRegister, Token, UsuarioOut

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/register", response_model=UsuarioOut, status_code=status.HTTP_201_CREATED)
def register_parent(payload: PadreRegister, db: Session = Depends(get_db)) -> Usuario:
    existing = db.scalar(select(Usuario).where(Usuario.correo == payload.correo.lower()))
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe una cuenta con ese correo")

    user = Usuario(
        nombre_completo=payload.nombre_completo,
        correo=payload.correo.lower(),
        password_hash=hash_password(payload.password),
        rol=RolUsuario.PADRE,
        telefono_principal=payload.telefono_principal,
        telefono_secundario=payload.telefono_secundario,
        domicilio=payload.domicilio,
        centro_id=None,
        activo=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)) -> Token:
    user = db.scalar(select(Usuario).where(Usuario.correo == form_data.username.lower()))
    if not user or not user.activo or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")
    token = create_access_token(str(user.id))
    return Token(access_token=token)


@router.get("/me", response_model=UsuarioOut)
def me(current_user: Usuario = Depends(get_current_user)) -> Usuario:
    return current_user
