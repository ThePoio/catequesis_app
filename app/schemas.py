from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import RolUsuario


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CentroCreate(BaseModel):
    nombre: str
    direccion: str
    activo: bool = True


class CentroOut(CentroCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class LibroCreate(BaseModel):
    nombre: str
    orden: int = Field(ge=1)
    activo: bool = True


class LibroOut(LibroCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class UsuarioBase(BaseModel):
    nombre_completo: str
    correo: EmailStr
    telefono_principal: str
    telefono_secundario: str | None = None
    domicilio: str


class UsuarioOut(UsuarioBase):
    id: int
    rol: RolUsuario
    centro_id: int | None
    activo: bool

    model_config = ConfigDict(from_attributes=True)


class PadreRegister(UsuarioBase):
    password: str = Field(min_length=8)


class UsuarioCreateStaff(UsuarioBase):
    password: str = Field(min_length=8)
    rol: RolUsuario
    centro_id: int | None = None
    activo: bool = True


class ProfileUpdate(BaseModel):
    nombre_completo: str | None = None
    telefono_principal: str | None = None
    telefono_secundario: str | None = None
    domicilio: str | None = None


class NinoBase(BaseModel):
    nombre_completo: str
    fecha_nacimiento: date
    libro_id: int
    centro_id: int
    nombre_padre_1: str
    nombre_padre_2: str | None = None
    domicilio: str
    telefono_1: str
    telefono_2: str | None = None


class NinoCreate(NinoBase):
    pass


class NinoUpdate(BaseModel):
    nombre_completo: str | None = None
    fecha_nacimiento: date | None = None
    libro_id: int | None = None
    centro_id: int | None = None
    nombre_padre_1: str | None = None
    nombre_padre_2: str | None = None
    domicilio: str | None = None
    telefono_1: str | None = None
    telefono_2: str | None = None
    activo: bool | None = None


class NinoOut(NinoBase):
    id: int
    padre_id: int
    activo: bool

    model_config = ConfigDict(from_attributes=True)


class StaffCenterUpdate(BaseModel):
    centro_id: int | None = None
    activo: bool | None = None


class CodigoSelloCreate(BaseModel):
    domingo_fecha: date


class CodigoSelloOut(BaseModel):
    id: int
    codigo: str
    centro_id: int
    domingo_fecha: date
    generado_por_id: int
    usado: bool

    model_config = ConfigDict(from_attributes=True)


class CanjearCodigoPayload(BaseModel):
    codigo: str


class SelloDomingoOut(BaseModel):
    id: int
    nino_id: int
    codigo_id: int
    centro_id: int
    domingo_fecha: date
    canjeado_en: datetime

    model_config = ConfigDict(from_attributes=True)
