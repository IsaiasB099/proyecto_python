"""Fixtures: cada prueba usa su propia base en memoria."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.database import Base, activar_claves_foraneas, obtener_sesion
from app.main import app


@pytest.fixture
def cliente() -> Iterator[TestClient]:
    """Cliente HTTP conectado a una base vacía y descartable."""
    # StaticPool comparte una única conexión: en SQLite en memoria, cada
    # conexión nueva sería otra base vacía.
    motor = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    activar_claves_foraneas(motor)
    Base.metadata.create_all(motor)

    def sesion_de_prueba() -> Iterator[Session]:
        with Session(motor) as sesion:
            yield sesion

    app.dependency_overrides[obtener_sesion] = sesion_de_prueba
    # Sin `with`, TestClient no ejecuta el arranque que crea la base real.
    yield TestClient(app)
    app.dependency_overrides.clear()
    motor.dispose()


@pytest.fixture
def usuario_id(cliente: TestClient) -> int:
    """Id de un usuario ya creado."""
    respuesta = cliente.post(
        "/usuarios", json={"nombre": "Ana", "email": "ana@ejemplo.com"}
    )
    return respuesta.json()["id"]
