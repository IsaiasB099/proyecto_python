"""Pruebas de /usuarios."""

import pytest
from fastapi.testclient import TestClient


def test_crear_y_obtener(cliente: TestClient) -> None:
    respuesta = cliente.post(
        "/usuarios", json={"nombre": " Ana ", "email": "Ana@Ejemplo.com"}
    )
    assert respuesta.status_code == 201
    usuario = respuesta.json()
    assert usuario == {"id": 1, "nombre": "Ana", "email": "ana@ejemplo.com"}
    assert cliente.get("/usuarios/1").json() == usuario


@pytest.mark.parametrize(
    "datos",
    [
        {"nombre": "Ana"},
        {"nombre": "   ", "email": "ana@ejemplo.com"},
        {"nombre": "Ana", "email": "sin-arroba"},
        {"nombre": "Ana", "email": "ana@ejemplo..com"},
        {"nombre": "Ana", "email": "ana@ejemplo.com", "edad": 30},
    ],
)
def test_crear_invalido_da_422(cliente: TestClient, datos: dict) -> None:
    assert cliente.post("/usuarios", json=datos).status_code == 422


def test_email_repetido_da_409(cliente: TestClient, usuario_id: int) -> None:
    respuesta = cliente.post(
        "/usuarios", json={"nombre": "Otra", "email": "ANA@ejemplo.com"}
    )
    assert respuesta.status_code == 409
    assert "ana@ejemplo.com" in respuesta.json()["detail"]


def test_listar_pagina(cliente: TestClient) -> None:
    for n in range(3):
        cliente.post("/usuarios", json={"nombre": f"U{n}", "email": f"u{n}@x.com"})
    pagina = cliente.get("/usuarios?page=2&limit=2").json()
    assert [u["nombre"] for u in pagina["items"]] == ["U2"]
    assert (pagina["total"], pagina["paginas"]) == (3, 2)


def test_actualizar_solo_lo_enviado(cliente: TestClient, usuario_id: int) -> None:
    respuesta = cliente.patch(f"/usuarios/{usuario_id}", json={"nombre": "Ana B"})
    assert respuesta.status_code == 200
    assert respuesta.json()["nombre"] == "Ana B"
    assert respuesta.json()["email"] == "ana@ejemplo.com"


def test_actualizar_a_email_ajeno_da_409(
    cliente: TestClient, usuario_id: int
) -> None:
    cliente.post("/usuarios", json={"nombre": "Luz", "email": "luz@x.com"})
    respuesta = cliente.patch(f"/usuarios/{usuario_id}", json={"email": "luz@x.com"})
    assert respuesta.status_code == 409


def test_borrar(cliente: TestClient, usuario_id: int) -> None:
    assert cliente.delete(f"/usuarios/{usuario_id}").status_code == 204
    assert cliente.get(f"/usuarios/{usuario_id}").status_code == 404


def test_borrar_con_tareas_da_409(cliente: TestClient, usuario_id: int) -> None:
    cliente.post("/tareas", json={"titulo": "Leer", "usuario_id": usuario_id})
    assert cliente.delete(f"/usuarios/{usuario_id}").status_code == 409
    assert cliente.get(f"/usuarios/{usuario_id}").status_code == 200
    assert cliente.get("/tareas").json()["total"] == 1


@pytest.mark.parametrize("metodo", ["GET", "PATCH", "DELETE"])
def test_inexistente_da_404(cliente: TestClient, metodo: str) -> None:
    cuerpo = {"nombre": "X"} if metodo == "PATCH" else None
    assert cliente.request(metodo, "/usuarios/99", json=cuerpo).status_code == 404
