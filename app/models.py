import enum
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class RolUsuario(str, enum.Enum):
    ADMINISTRADOR = "ADMINISTRADOR"
    COORDINADOR = "COORDINADOR"
    CATEQUISTA = "CATEQUISTA"
    PADRE = "PADRE"


class CentroCatequesis(Base):
    __tablename__ = "centros_catequesis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    direccion: Mapped[str] = mapped_column(String(250), nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    usuarios: Mapped[list["Usuario"]] = relationship(back_populates="centro")
    ninos: Mapped[list["Nino"]] = relationship(back_populates="centro")
    codigos_sello: Mapped[list["CodigoSello"]] = relationship(back_populates="centro")


class LibroGrado(Base):
    __tablename__ = "libros_grados"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    orden: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    ninos: Mapped[list["Nino"]] = relationship(back_populates="libro")


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre_completo: Mapped[str] = mapped_column(String(150), nullable=False)
    correo: Mapped[str] = mapped_column(String(180), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    rol: Mapped[RolUsuario] = mapped_column(Enum(RolUsuario, name="rol_usuario"), nullable=False)
    telefono_principal: Mapped[str] = mapped_column(String(30), nullable=False)
    telefono_secundario: Mapped[str] = mapped_column(String(30), nullable=True)
    domicilio: Mapped[str] = mapped_column(String(250), nullable=False)
    centro_id: Mapped[int] = mapped_column(ForeignKey("centros_catequesis.id"), nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    centro: Mapped["CentroCatequesis"] = relationship(back_populates="usuarios")
    ninos_a_cargo: Mapped[list["Nino"]] = relationship(back_populates="padre", foreign_keys="Nino.padre_id")
    codigos_generados: Mapped[list["CodigoSello"]] = relationship(back_populates="generado_por", foreign_keys="CodigoSello.generado_por_id")


class Nino(Base):
    __tablename__ = "ninos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre_completo: Mapped[str] = mapped_column(String(150), nullable=False)
    fecha_nacimiento: Mapped[date] = mapped_column(Date, nullable=False)
    libro_id: Mapped[int] = mapped_column(ForeignKey("libros_grados.id"), nullable=False)
    centro_id: Mapped[int] = mapped_column(ForeignKey("centros_catequesis.id"), nullable=False)
    padre_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    nombre_padre_1: Mapped[str] = mapped_column(String(150), nullable=False)
    nombre_padre_2: Mapped[str] = mapped_column(String(150), nullable=True)
    domicilio: Mapped[str] = mapped_column(String(250), nullable=False)
    telefono_1: Mapped[str] = mapped_column(String(30), nullable=False)
    telefono_2: Mapped[str] = mapped_column(String(30), nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    libro: Mapped[LibroGrado] = relationship(back_populates="ninos")
    centro: Mapped[CentroCatequesis] = relationship(back_populates="ninos")
    padre: Mapped[Usuario] = relationship(back_populates="ninos_a_cargo", foreign_keys=[padre_id])
    sellos: Mapped[list["SelloDomingo"]] = relationship(back_populates="nino")


class CodigoSello(Base):
    __tablename__ = "codigos_sello"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    codigo: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    centro_id: Mapped[int] = mapped_column(ForeignKey("centros_catequesis.id"), nullable=False)
    domingo_fecha: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    generado_por_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    usado: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    usado_por_nino_id: Mapped[int] = mapped_column(ForeignKey("ninos.id"), nullable=True)
    usado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    centro: Mapped[CentroCatequesis] = relationship(back_populates="codigos_sello")
    generado_por: Mapped[Usuario] = relationship(back_populates="codigos_generados", foreign_keys=[generado_por_id])
    sellos: Mapped[list["SelloDomingo"]] = relationship(back_populates="codigo")


class SelloDomingo(Base):
    __tablename__ = "sellos_domingo"
    __table_args__ = (
        UniqueConstraint("nino_id", "domingo_fecha", name="uq_sello_nino_domingo"),
        UniqueConstraint("codigo_id", name="uq_sello_codigo_unico"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nino_id: Mapped[int] = mapped_column(ForeignKey("ninos.id"), nullable=False)
    codigo_id: Mapped[int] = mapped_column(ForeignKey("codigos_sello.id"), nullable=False)
    centro_id: Mapped[int] = mapped_column(ForeignKey("centros_catequesis.id"), nullable=False)
    domingo_fecha: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    canjeado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    nino: Mapped[Nino] = relationship(back_populates="sellos")
    codigo: Mapped[CodigoSello] = relationship(back_populates="sellos")
