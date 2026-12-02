"""Pruebas de las páginas HTML."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import obtener_sesion
from app.main import app
from app.modelos import Actividad, Pregunta


@pytest.fixture
def sesion():
    motor = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(motor)
    with Session(motor) as sesion:
        yield sesion


@pytest.fixture
def cliente(sesion):
    app.dependency_overrides[obtener_sesion] = lambda: sesion
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_pagina_actividades_muestra_datos_de_una_actividad(cliente, sesion):
    actividad = Actividad(
        titulo="Lectura de prueba",
        descripcion="Una breve actividad de lectura.",
        orden=1,
    )
    sesion.add(actividad)
    sesion.flush()
    sesion.add_all(
        [
            Pregunta(
                enunciado=f"Pregunta {numero}",
                opciones=["A", "B", "C"],
                respuesta_correcta="A",
                actividad_id=actividad.id,
            )
            for numero in range(1, 3)
        ]
    )
    sesion.commit()

    respuesta = cliente.get("/actividades")

    assert respuesta.status_code == 200
    assert actividad.titulo in respuesta.text
    assert actividad.descripcion in respuesta.text
    assert "2 preguntas" in respuesta.text
