"""Pruebas de enlaces, códigos y redirección."""

import pytest
from flask import Flask
from flask.testing import FlaskClient
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.enlaces import routes
from app.enlaces.codigos import ALFABETO, LARGO, generar_codigo
from app.models import Enlace, db

URL = "https://example.com/pagina?a=1&b=2"


def crear(cliente: FlaskClient, url: str = URL) -> None:
    """Crea un enlace desde el formulario."""
    assert cliente.post("/enlaces", data={"url": url}).status_code == 302


def leer(app: Flask) -> list[Enlace]:
    """Devuelve lo que hay realmente guardado en la base."""
    with app.app_context():
        return list(db.session.scalars(select(Enlace).order_by(Enlace.id)))


def test_codigo_es_base62() -> None:
    codigo = generar_codigo()
    assert len(codigo) == LARGO
    assert set(codigo) <= set(ALFABETO)
    assert len(set(ALFABETO)) == 62


def test_crear_y_listar_solo_los_propios(
    app: Flask, ana: FlaskClient, beto: FlaskClient
) -> None:
    crear(ana)
    codigo = leer(app)[0].codigo
    assert codigo in ana.get("/enlaces").text
    assert codigo not in beto.get("/enlaces").text


@pytest.mark.parametrize(
    "url",
    ["", "example.com", "javascript:alert(1)", "file:///etc/passwd",
     "https://", "https://a b.com", "http://[mal"],
)
def test_url_invalida(app: Flask, ana: FlaskClient, url: str) -> None:
    respuesta = ana.post("/enlaces", data={"url": url})
    assert respuesta.status_code == 200
    assert 'class="error"' in respuesta.text
    assert leer(app) == []


def test_editar_conserva_codigo_y_visitas(app: Flask, ana: FlaskClient) -> None:
    crear(ana)
    antes = leer(app)[0]
    ana.get(f"/{antes.codigo}")
    ana.post(f"/enlaces/{antes.id}/editar", data={"url": "https://example.org"})

    despues = leer(app)[0]
    assert despues.url == "https://example.org"
    assert (despues.codigo, despues.visitas) == (antes.codigo, 1)


def test_borrar(app: Flask, ana: FlaskClient) -> None:
    crear(ana)
    enlace = leer(app)[0]
    ana.post(f"/enlaces/{enlace.id}/borrar")
    assert leer(app) == []
    assert ana.get(f"/{enlace.codigo}").status_code == 404


def test_no_se_toca_un_enlace_ajeno(
    app: Flask, ana: FlaskClient, beto: FlaskClient
) -> None:
    crear(ana)
    ruta = f"/enlaces/{leer(app)[0].id}"

    assert beto.get(f"{ruta}/editar").status_code == 404
    datos = {"url": "https://malo.example"}
    assert beto.post(f"{ruta}/editar", data=datos).status_code == 404
    assert beto.post(f"{ruta}/borrar").status_code == 404
    assert [e.url for e in leer(app)] == [URL]


def test_redirige_y_cuenta_visitas(
    app: Flask, ana: FlaskClient, cliente: FlaskClient
) -> None:
    crear(ana)
    codigo = leer(app)[0].codigo
    for _ in range(3):
        respuesta = cliente.get(f"/{codigo}")
        assert respuesta.status_code == 302
        assert respuesta.location == URL
    assert leer(app)[0].visitas == 3


def test_codigo_inexistente(cliente: FlaskClient) -> None:
    assert cliente.get("/noesta").status_code == 404


def test_si_el_codigo_choca_se_genera_otro(
    app: Flask, ana: FlaskClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    codigos = iter(["aaaaaa", "aaaaaa", "bbbbbb"])
    monkeypatch.setattr(routes, "generar_codigo", lambda: next(codigos))
    crear(ana)
    crear(ana)
    assert [e.codigo for e in leer(app)] == ["aaaaaa", "bbbbbb"]


def test_la_base_rechaza_codigos_repetidos(app: Flask, ana: FlaskClient) -> None:
    with app.app_context():
        for _ in range(2):
            db.session.add(Enlace(codigo="aaaaaa", url=URL, usuario_id=1))
        with pytest.raises(IntegrityError):
            db.session.commit()
