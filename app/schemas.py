from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field, field_validator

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
    nombre_completo: str = Field(min_length=1, max_length=150)
    fecha_nacimiento: date
    libro_id: int = Field(gt=0)
    centro_id: int = Field(gt=0)
    nombre_padre_1: str = Field(min_length=1, max_length=150)
    nombre_padre_2: str | None = Field(default=None, max_length=150)
    domicilio: str = Field(min_length=1, max_length=250)
    telefono_1: str = Field(min_length=1, max_length=30)
    telefono_2: str | None = Field(default=None, max_length=30)

    @field_validator("fecha_nacimiento")
    @classmethod
    def validate_birth_date(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("La fecha de nacimiento no puede ser futura")
        return value

    @field_validator("nombre_completo", "nombre_padre_1", "domicilio", "telefono_1")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Este campo es obligatorio")
        return value

    @field_validator("nombre_padre_2", "telefono_2")
    @classmethod
    def strip_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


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

    @computed_field
    @property
    def edad(self) -> int:
        today = date.today()
        return today.year - self.fecha_nacimiento.year - (
            (today.month, today.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day)
        )


class NinoRegistrationOptions(BaseModel):
    centros: list[CentroOut]
    libros: list[LibroOut]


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
