from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db import get_db
from app.models import Nino, RolUsuario, Usuario

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Usuario:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No autorizado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
    except (ValueError, KeyError, TypeError):
        raise credentials_error

    user = db.get(Usuario, user_id)
    if not user or not user.activo:
        raise credentials_error
    return user


def require_roles(*roles: RolUsuario) -> Callable[[Usuario], Usuario]:
    def role_dependency(current_user: Usuario = Depends(get_current_user)) -> Usuario:
        if current_user.rol not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes permisos para este recurso")
        return current_user

    return role_dependency


def ensure_catechist_center_scope(current_user: Usuario, centro_id: int) -> None:
    if current_user.rol == RolUsuario.CATEQUISTA:
        if current_user.centro_id is None or current_user.centro_id != centro_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acceso restringido al centro asignado")


def ensure_parent_child_scope(current_user: Usuario, nino: Nino) -> None:
    if current_user.rol == RolUsuario.PADRE and nino.padre_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Este niño no pertenece a tu cuenta")
