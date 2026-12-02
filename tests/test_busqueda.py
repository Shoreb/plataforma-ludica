"""Pruebas de búsqueda de actividades."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import obtener_sesion
from app.main import app
from app.modelos import Actividad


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


@pytest.fixture
def actividades(sesion):
    sesion.add_all(
        [
            Actividad(titulo="Lectura inicial", descripcion="", orden=1),
            Actividad(titulo="LECTURA avanzada", descripcion="", orden=2),
            Actividad(titulo="Matemáticas", descripcion="", orden=3),
        ]
    )
    sesion.commit()


def test_buscar_filtra_por_titulo_sin_distinguir_mayusculas(
    cliente, actividades
):
    respuesta = cliente.get("/api/actividades", params={"buscar": "lEcTuRa"})

    assert respuesta.status_code == 200
    assert [actividad["titulo"] for actividad in respuesta.json()] == [
        "Lectura inicial",
        "LECTURA avanzada",
    ]


def test_sin_buscar_devuelve_todas_las_actividades(cliente, actividades):
    respuesta = cliente.get("/api/actividades")

    assert respuesta.status_code == 200
    assert [actividad["titulo"] for actividad in respuesta.json()] == [
        "Lectura inicial",
        "LECTURA avanzada",
        "Matemáticas",
    ]
