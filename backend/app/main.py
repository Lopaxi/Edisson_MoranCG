from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from .database import Base, SessionLocal, engine, get_db
from .models import Estudiante, ProgramaAcademico
from .schemas import EstudianteIn, EstudianteOut, ProgramaOut


PROGRAMAS_INICIALES = [
    "Administración de Empresas",
    "Contaduría Pública",
    "Derecho",
    "Ingeniería Agroindustrial",
    "Ingeniería Civil",
    "Ingeniería de Sistemas",
    "Ingeniería Electrónica",
    "Medicina",
    "Psicología",
    "Licenciatura en Lengua Castellana y Literatura",
]


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        existentes = set(db.scalars(select(ProgramaAcademico.nombre)).all())
        db.add_all(
            ProgramaAcademico(nombre=nombre)
            for nombre in PROGRAMAS_INICIALES
            if nombre not in existentes
        )
        db.commit()
    yield


app = FastAPI(title="API de Gestión Académica", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def student_response(estudiante: Estudiante) -> EstudianteOut:
    return EstudianteOut(
        id=estudiante.id,
        codigo_estudiante=estudiante.codigo_estudiante,
        nombres=estudiante.nombres,
        apellidos=estudiante.apellidos,
        fecha_nacimiento=estudiante.fecha_nacimiento,
        genero=estudiante.genero,
        programa_academico_id=estudiante.programa_academico_id,
        programa_academico=estudiante.programa.nombre,
        direccion=estudiante.direccion,
        telefono=estudiante.telefono,
    )


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/programas", response_model=list[ProgramaOut])
def listar_programas(db: Session = Depends(get_db)):
    return db.scalars(select(ProgramaAcademico).order_by(ProgramaAcademico.nombre)).all()


@app.get("/api/estudiantes", response_model=list[EstudianteOut])
def listar_estudiantes(db: Session = Depends(get_db)):
    estudiantes = db.scalars(
        select(Estudiante).options(joinedload(Estudiante.programa)).order_by(Estudiante.apellidos)
    ).all()
    return [student_response(estudiante) for estudiante in estudiantes]


@app.get("/api/estudiantes/{estudiante_id}", response_model=EstudianteOut)
def obtener_estudiante(estudiante_id: int, db: Session = Depends(get_db)):
    estudiante = db.scalar(
        select(Estudiante)
        .options(joinedload(Estudiante.programa))
        .where(Estudiante.id == estudiante_id)
    )
    if estudiante is None:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado.")
    return student_response(estudiante)


@app.post("/api/estudiantes", response_model=EstudianteOut, status_code=status.HTTP_201_CREATED)
def crear_estudiante(data: EstudianteIn, db: Session = Depends(get_db)):
    if db.scalar(
        select(Estudiante.id).where(Estudiante.codigo_estudiante == data.codigo_estudiante)
    ):
        raise HTTPException(status_code=409, detail="El código de estudiante ya está registrado.")
    if db.get(ProgramaAcademico, data.programa_academico_id) is None:
        raise HTTPException(status_code=404, detail="Programa académico no encontrado.")

    estudiante = Estudiante(**data.model_dump())
    db.add(estudiante)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="No fue posible registrar el estudiante.") from exc
    db.refresh(estudiante)
    return student_response(estudiante)


@app.put("/api/estudiantes/{estudiante_id}", response_model=EstudianteOut)
def actualizar_estudiante(estudiante_id: int, data: EstudianteIn, db: Session = Depends(get_db)):
    estudiante = db.get(Estudiante, estudiante_id)
    if estudiante is None:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado.")
    codigo_duplicado = db.scalar(
        select(Estudiante.id).where(
            Estudiante.codigo_estudiante == data.codigo_estudiante,
            Estudiante.id != estudiante_id,
        )
    )
    if codigo_duplicado:
        raise HTTPException(status_code=409, detail="El código de estudiante ya está registrado.")
    if db.get(ProgramaAcademico, data.programa_academico_id) is None:
        raise HTTPException(status_code=404, detail="Programa académico no encontrado.")

    for campo, valor in data.model_dump().items():
        setattr(estudiante, campo, valor)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="No fue posible actualizar el estudiante.") from exc
    db.refresh(estudiante)
    return student_response(estudiante)


@app.delete("/api/estudiantes/{estudiante_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_estudiante(estudiante_id: int, db: Session = Depends(get_db)):
    estudiante = db.get(Estudiante, estudiante_id)
    if estudiante is None:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado.")
    db.delete(estudiante)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
