from uuid import uuid4

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import delete

from app.database import SessionLocal
from app.main import app
from app.models import Estudiante


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_student_crud_and_validation(client: TestClient):
    programs = client.get("/api/programas")
    assert programs.status_code == 200
    assert len(programs.json()) == 10

    program_id = programs.json()[0]["id"]
    code = str(uuid4().int)[:15]
    payload = {
        "codigo_estudiante": code,
        "nombres": "Ana",
        "apellidos": "Pérez",
        "fecha_nacimiento": "2002-04-15",
        "genero": "Femenino",
        "programa_academico_id": program_id,
        "direccion": "Carrera 1",
        "telefono": "0031012345",
    }

    invalid_code = {**payload, "codigo_estudiante": "12A"}
    assert client.post("/api/estudiantes", json=invalid_code).status_code == 422
    future_date = {**payload, "fecha_nacimiento": "2999-01-01"}
    assert client.post("/api/estudiantes", json=future_date).status_code == 422

    try:
        created = client.post("/api/estudiantes", json=payload)
        assert created.status_code == 201
        student = created.json()
        assert student["codigo_estudiante"] == code
        assert student["telefono"] == "0031012345"
        assert student["programa_academico"]

        assert client.post("/api/estudiantes", json=payload).status_code == 409
        updated_payload = {**payload, "nombres": "Ana María"}
        updated = client.put(f"/api/estudiantes/{student['id']}", json=updated_payload)
        assert updated.status_code == 200
        assert updated.json()["nombres"] == "Ana María"

        assert client.delete(f"/api/estudiantes/{student['id']}").status_code == 204
        assert client.get(f"/api/estudiantes/{student['id']}").status_code == 404
    finally:
        with SessionLocal() as db:
            db.execute(delete(Estudiante).where(Estudiante.codigo_estudiante == code))
            db.commit()
