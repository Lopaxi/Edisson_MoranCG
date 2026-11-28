from datetime import date

from sqlalchemy import Date, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class ProgramaAcademico(Base):
    __tablename__ = "programas_academicos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)

    estudiantes: Mapped[list["Estudiante"]] = relationship(back_populates="programa")


class Estudiante(Base):
    __tablename__ = "formulario_crud"
    __table_args__ = (UniqueConstraint("codigo_estudiante", name="uq_codigo_estudiante"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    codigo_estudiante: Mapped[str] = mapped_column(String(30), nullable=False)
    nombres: Mapped[str] = mapped_column(String(120), nullable=False)
    apellidos: Mapped[str] = mapped_column(String(120), nullable=False)
    fecha_nacimiento: Mapped[date] = mapped_column(Date, nullable=False)
    genero: Mapped[str] = mapped_column(String(40), nullable=False)
    programa_academico_id: Mapped[int] = mapped_column(
        ForeignKey("programas_academicos.id"), nullable=False
    )
    direccion: Mapped[str | None] = mapped_column(String(255), nullable=True)
    telefono: Mapped[str | None] = mapped_column(String(30), nullable=True)

    programa: Mapped[ProgramaAcademico] = relationship(back_populates="estudiantes")
