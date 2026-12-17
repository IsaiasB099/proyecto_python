"""Pruebas de cuentas, sesión y CSRF."""

import re

import pytest
from flask import Flask
from flask.testing import FlaskClient
from sqlalchemy import select, text

from app import create_app
from app.models import Usuario, db
from config import ConfigPruebas
from tests.conftest import PASSWORD


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [
        ("GET", "/enlaces"),
        ("POST", "/enlaces"),
        ("GET", "/enlaces/1/editar"),
        ("POST", "/enlaces/1/editar"),
        ("POST", "/enlaces/1/borrar"),
    ],
)
def test_sin_login_redirige(cliente: FlaskClient, metodo: str, ruta: str) -> None:
    respuesta = cliente.open(ruta, method=metodo)
    assert respuesta.status_code == 302
    assert respuesta.location == "/login"


def test_password_no_queda_en_texto_plano(app: Flask, ana: FlaskClient) -> None:
    with app.app_context():
        fila = db.session.execute(text("SELECT * FROM usuarios")).one()
        assert all(PASSWORD not in str(valor) for valor in fila)
        assert db.session.scalar(select(Usuario)).verificar_password(PASSWORD)


def test_logout_y_login(ana: FlaskClient) -> None:
    ana.post("/logout")
    assert ana.get("/enlaces").status_code == 302

    ana.post("/login", data={"nombre": "ana", "password": PASSWORD})
    assert ana.get("/enlaces").status_code == 200


@pytest.mark.parametrize(
    ("nombre", "password"), [("ana", "equivocada"), ("nadie", PASSWORD)]
)
def test_login_incorrecto(
    ana: FlaskClient, cliente: FlaskClient, nombre: str, password: str
) -> None:
    respuesta = cliente.post("/login", data={"nombre": nombre, "password": password})
    assert "Usuario o contraseña incorrectos" in respuesta.text
    assert cliente.get("/enlaces").status_code == 302


@pytest.mark.parametrize(
    ("datos", "error"),
    [
        ({"nombre": "ana"}, "Ese usuario ya existe"),
        ({"password": "corta", "repetir": "corta"}, "entre 8 y 128"),
        ({"repetir": "otra-cosa"}, "no coinciden"),
        ({"nombre": "con espacio"}, "Solo letras"),
    ],
)
def test_registro_invalido(
    ana: FlaskClient, cliente: FlaskClient, datos: dict[str, str], error: str
) -> None:
    base = {"nombre": "nuevo", "password": PASSWORD, "repetir": PASSWORD}
    respuesta = cliente.post("/registro", data=base | datos)
    assert respuesta.status_code == 200
    assert error in respuesta.text


def test_csrf_exige_el_token() -> None:
    class ConCsrf(ConfigPruebas):
        WTF_CSRF_ENABLED = True

    app = create_app(ConCsrf)
    cliente = app.test_client()
    datos = {"nombre": "ana", "password": PASSWORD, "repetir": PASSWORD}

    for ruta in ("/registro", "/login", "/logout", "/enlaces", "/enlaces/1/borrar"):
        assert cliente.post(ruta, data=datos).status_code == 400

    pagina = cliente.get("/registro").text
    token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', pagina).group(1)
    respuesta = cliente.post("/registro", data=datos | {"csrf_token": token})
    assert respuesta.status_code == 302
    with app.app_context():
        db.engine.dispose()
