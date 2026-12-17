"""Fixtures compartidas."""

from collections.abc import Callable, Iterator

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from app.models import db
from config import ConfigPruebas

PASSWORD = "secreta-123"


@pytest.fixture
def app() -> Iterator[Flask]:
    """App nueva con una base en memoria vacía."""
    app = create_app(ConfigPruebas)
    yield app
    with app.app_context():
        db.engine.dispose()


@pytest.fixture
def cliente(app: Flask) -> FlaskClient:
    """Navegador sin sesión."""
    return app.test_client()


@pytest.fixture
def entrar_como(app: Flask) -> Callable[[str], FlaskClient]:
    """Registra un usuario y devuelve su navegador con la sesión abierta."""

    def _entrar(nombre: str) -> FlaskClient:
        cliente = app.test_client()
        respuesta = cliente.post(
            "/registro",
            data={"nombre": nombre, "password": PASSWORD, "repetir": PASSWORD},
        )
        assert respuesta.status_code == 302
        return cliente

    return _entrar


@pytest.fixture
def ana(entrar_como: Callable[[str], FlaskClient]) -> FlaskClient:
    """Navegador de Ana."""
    return entrar_como("ana")


@pytest.fixture
def beto(entrar_como: Callable[[str], FlaskClient]) -> FlaskClient:
    """Navegador de Beto."""
    return entrar_como("beto")
