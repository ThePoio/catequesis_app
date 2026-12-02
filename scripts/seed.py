from datetime import date
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from sqlalchemy import select

from app.core.security import hash_password
from app.db import SessionLocal, init_db
from app.models import CentroCatequesis, LibroGrado, Nino, RolUsuario, Usuario


def upsert_user(
    db,
    correo: str,
    nombre_completo: str,
    rol: RolUsuario,
    telefono_principal: str,
    domicilio: str,
    password: str,
    centro_id: int | None = None,
) -> Usuario:
    user = db.scalar(select(Usuario).where(Usuario.correo == correo))
    if user:
        user.nombre_completo = nombre_completo
        user.rol = rol
        user.telefono_principal = telefono_principal
        user.domicilio = domicilio
        user.centro_id = centro_id
        user.activo = True
        user.password_hash = hash_password(password)
        return user

    user = Usuario(
        nombre_completo=nombre_completo,
        correo=correo,
        password_hash=hash_password(password),
        rol=rol,
        telefono_principal=telefono_principal,
        domicilio=domicilio,
        centro_id=centro_id,
        activo=True,
    )
    db.add(user)
    return user


def run_seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        centro_1 = db.scalar(select(CentroCatequesis).where(CentroCatequesis.nombre == "Parroquia San José"))
        if not centro_1:
            centro_1 = CentroCatequesis(nombre="Parroquia San José", direccion="Calle 1 #123", activo=True)
            db.add(centro_1)

        centro_2 = db.scalar(select(CentroCatequesis).where(CentroCatequesis.nombre == "Parroquia Santa María"))
        if not centro_2:
            centro_2 = CentroCatequesis(nombre="Parroquia Santa María", direccion="Avenida Central #456", activo=True)
            db.add(centro_2)

        libro_1 = db.scalar(select(LibroGrado).where(LibroGrado.orden == 1))
        if not libro_1:
            libro_1 = LibroGrado(nombre="Iniciación", orden=1, activo=True)
            db.add(libro_1)

        libro_2 = db.scalar(select(LibroGrado).where(LibroGrado.orden == 2))
        if not libro_2:
            libro_2 = LibroGrado(nombre="Seguimiento", orden=2, activo=True)
            db.add(libro_2)

        db.flush()

        admin = upsert_user(
            db=db,
            correo="admin@catequesis.local",
            nombre_completo="Administrador General",
            rol=RolUsuario.ADMINISTRADOR,
            telefono_principal="5551000001",
            domicilio="Oficina Parroquial",
            password="Admin12345!",
        )
        coordinator = upsert_user(
            db=db,
            correo="coordinador@catequesis.local",
            nombre_completo="Coordinador Zona Norte",
            rol=RolUsuario.COORDINADOR,
            telefono_principal="5551000002",
            domicilio="Colonia Centro",
            password="Coord12345!",
            centro_id=centro_1.id,
        )
        catechist = upsert_user(
            db=db,
            correo="catequista@catequesis.local",
            nombre_completo="Catequista María López",
            rol=RolUsuario.CATEQUISTA,
            telefono_principal="5551000003",
            domicilio="Barrio San Juan",
            password="Cateq12345!",
            centro_id=centro_1.id,
        )
        parent = upsert_user(
            db=db,
            correo="padre@catequesis.local",
            nombre_completo="Padre de Familia Demo",
            rol=RolUsuario.PADRE,
            telefono_principal="5551000004",
            domicilio="Fraccionamiento Los Olivos",
            password="Padre12345!",
        )

        db.flush()

        sample_child = db.scalar(select(Nino).where(Nino.nombre_completo == "Niño Demo"))
        if not sample_child:
            sample_child = Nino(
                nombre_completo="Niño Demo",
                fecha_nacimiento=date(2016, 5, 15),
                libro_id=libro_1.id,
                centro_id=centro_1.id,
                padre_id=parent.id,
                nombre_padre_1=parent.nombre_completo,
                domicilio=parent.domicilio,
                telefono_1=parent.telefono_principal,
                activo=True,
            )
            db.add(sample_child)

        db.commit()
        print("Seed completado: centros, libros, usuarios y niño de prueba creados/actualizados.")
        print("Usuarios demo:")
        print(" - ADMINISTRADOR: admin@catequesis.local / Admin12345!")
        print(" - COORDINADOR: coordinador@catequesis.local / Coord12345!")
        print(" - CATEQUISTA: catequista@catequesis.local / Cateq12345!")
        print(" - PADRE: padre@catequesis.local / Padre12345!")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
