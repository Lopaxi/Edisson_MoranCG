from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProgramaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str


class EstudianteIn(BaseModel):
    codigo_estudiante: Annotated[str, Field(min_length=1, max_length=30)]
    nombres: Annotated[str, Field(min_length=1, max_length=120)]
    apellidos: Annotated[str, Field(min_length=1, max_length=120)]
    fecha_nacimiento: date
    genero: Annotated[str, Field(min_length=1, max_length=40)]
    programa_academico_id: int
    direccion: Annotated[str | None, Field(max_length=255)] = None
    telefono: Annotated[str | None, Field(max_length=30)] = None

    @field_validator("codigo_estudiante")
    @classmethod
    def codigo_solo_digitos(cls, value: str) -> str:
        if not value.isascii() or not value.isdigit():
            raise ValueError("El código de estudiante debe contener solo dígitos.")
        return value

    @field_validator("telefono")
    @classmethod
    def telefono_solo_digitos(cls, value: str | None) -> str | None:
        if value is not None and value and (not value.isascii() or not value.isdigit()):
            raise ValueError("El teléfono debe contener solo dígitos.")
        return value

    @field_validator("nombres", "apellidos", "genero")
    @classmethod
    def texto_no_vacio(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Este campo no puede estar vacío.")
        return value.strip()

    @field_validator("fecha_nacimiento")
    @classmethod
    def fecha_no_futura(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("La fecha de nacimiento no puede ser futura.")
        return value


class EstudianteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo_estudiante: str
    nombres: str
    apellidos: str
    fecha_nacimiento: date
    genero: str
    programa_academico_id: int
    programa_academico: str
    direccion: str | None
    telefono: str | None
