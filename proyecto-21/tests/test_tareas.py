"""Pruebas de /tareas."""

from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.database import RUTA_BD


def crear(cliente: TestClient, usuario_id: int, titulo: str, **extra: object) -> dict:
    """Crea una tarea y devuelve la respuesta."""
    respuesta = cliente.post(
        "/tareas", json={"titulo": titulo, "usuario_id": usuario_id, **extra}
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


def titulos(cliente: TestClient, consulta: str) -> list[str]:
    """Títulos que devuelve GET /tareas con esa consulta."""
    respuesta = cliente.get(f"/tareas?{consulta}")
    assert respuesta.status_code == 200, respuesta.text
    return [t["titulo"] for t in respuesta.json()["items"]]


# --- Crear y obtener ---


def test_crear_con_valores_por_defecto(cliente: TestClient, usuario_id: int) -> None:
    tarea = crear(cliente, usuario_id, "Leer")
    assert tarea["estado"] == "pendiente"
    assert tarea["prioridad"] == 3
    assert tarea["descripcion"] == ""
    assert tarea["etiquetas"] == []
    # La fecha sale con zona horaria (UTC), para que no sea ambigua.
    assert datetime.fromisoformat(tarea["creada_en"]).utcoffset() == timedelta(0)
    assert cliente.get(f"/tareas/{tarea['id']}").json() == tarea


def test_etiquetas_se_normalizan_y_reutilizan(
    cliente: TestClient, usuario_id: int
) -> None:
    una = crear(cliente, usuario_id, "A", etiquetas=["Urgente", " casa ", "CASA"])
    otra = crear(cliente, usuario_id, "B", etiquetas=["casa"])
    assert una["etiquetas"] == ["casa", "urgente"]
    assert otra["etiquetas"] == ["casa"]


@pytest.mark.parametrize(
    "cambio",
    [
        {"titulo": ""},
        {"titulo": "x" * 201},
        {"prioridad": 0},
        {"prioridad": 6},
        {"estado": "cancelada"},
        {"etiquetas": [" "]},
        {"usuario_id": 2**63},
        {"titul": "campo mal escrito"},
    ],
)
def test_crear_invalida_da_422(
    cliente: TestClient, usuario_id: int, cambio: dict
) -> None:
    datos = {"titulo": "Leer", "usuario_id": usuario_id} | cambio
    assert cliente.post("/tareas", json=datos).status_code == 422


def test_crear_sin_titulo_da_422(cliente: TestClient, usuario_id: int) -> None:
    respuesta = cliente.post("/tareas", json={"usuario_id": usuario_id})
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"][0]["loc"] == ["body", "titulo"]


def test_crear_para_usuario_inexistente_da_404(cliente: TestClient) -> None:
    respuesta = cliente.post("/tareas", json={"titulo": "Leer", "usuario_id": 99})
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "No existe el usuario 99"}


@pytest.mark.parametrize("metodo", ["GET", "PATCH", "DELETE"])
def test_inexistente_da_404(cliente: TestClient, metodo: str) -> None:
    cuerpo = {"titulo": "X"} if metodo == "PATCH" else None
    assert cliente.request(metodo, "/tareas/99", json=cuerpo).status_code == 404


@pytest.mark.parametrize("tarea_id", ["abc", "0", str(2**63)])
def test_id_invalido_da_422(cliente: TestClient, tarea_id: str) -> None:
    assert cliente.get(f"/tareas/{tarea_id}").status_code == 422


# --- Actualizar y borrar ---


def test_actualizar_solo_lo_enviado(cliente: TestClient, usuario_id: int) -> None:
    tarea = crear(cliente, usuario_id, "Leer", prioridad=5, etiquetas=["casa"])
    respuesta = cliente.patch(f"/tareas/{tarea['id']}", json={"estado": "hecha"})
    assert respuesta.status_code == 200
    assert respuesta.json() == tarea | {"estado": "hecha"}


def test_actualizar_reemplaza_etiquetas(cliente: TestClient, usuario_id: int) -> None:
    ruta = f"/tareas/{crear(cliente, usuario_id, 'A', etiquetas=['x', 'y'])['id']}"
    nueva = cliente.patch(ruta, json={"etiquetas": ["y", "z"]}).json()
    assert nueva["etiquetas"] == ["y", "z"]
    assert cliente.patch(ruta, json={"etiquetas": []}).json()["etiquetas"] == []


@pytest.mark.parametrize("cambio", [{"titulo": None}, {"prioridad": 9}])
def test_actualizar_invalido_da_422(
    cliente: TestClient, usuario_id: int, cambio: dict
) -> None:
    tarea = crear(cliente, usuario_id, "Leer")
    assert cliente.patch(f"/tareas/{tarea['id']}", json=cambio).status_code == 422
    assert cliente.get(f"/tareas/{tarea['id']}").json() == tarea


def test_reasignar_a_usuario_inexistente_da_404(
    cliente: TestClient, usuario_id: int
) -> None:
    tarea = crear(cliente, usuario_id, "Leer")
    respuesta = cliente.patch(f"/tareas/{tarea['id']}", json={"usuario_id": 99})
    assert respuesta.status_code == 404


def test_borrar_con_etiquetas(cliente: TestClient, usuario_id: int) -> None:
    tarea = crear(cliente, usuario_id, "Leer", etiquetas=["casa"])
    assert cliente.delete(f"/tareas/{tarea['id']}").status_code == 204
    assert cliente.get(f"/tareas/{tarea['id']}").status_code == 404


# --- Listado ---


def test_paginacion(cliente: TestClient, usuario_id: int) -> None:
    for n in range(1, 26):
        crear(cliente, usuario_id, f"T{n}")
    pagina = cliente.get("/tareas?page=2&limit=10").json()
    assert [t["titulo"] for t in pagina["items"]] == [f"T{n}" for n in range(11, 21)]
    assert {k: pagina[k] for k in ("total", "page", "limit", "paginas")} == {
        "total": 25,
        "page": 2,
        "limit": 10,
        "paginas": 3,
    }
    assert len(titulos(cliente, "page=3&limit=10")) == 5
    # Pasarse de la última página no es un error: no hay nada que mostrar.
    assert titulos(cliente, "page=4&limit=10") == []


def test_listado_vacio(cliente: TestClient) -> None:
    assert cliente.get("/tareas").json() == {
        "items": [],
        "total": 0,
        "page": 1,
        "limit": 10,
        "paginas": 0,
    }


def test_filtros(cliente: TestClient, usuario_id: int) -> None:
    otro = cliente.post("/usuarios", json={"nombre": "Luz", "email": "luz@x.com"})
    crear(cliente, usuario_id, "A", etiquetas=["casa", "urgente"])
    crear(cliente, usuario_id, "B", estado="hecha", etiquetas=["casa"])
    crear(cliente, otro.json()["id"], "C")
    assert titulos(cliente, "estado=pendiente") == ["A", "C"]
    assert titulos(cliente, f"usuario_id={usuario_id}") == ["A", "B"]
    assert titulos(cliente, "etiqueta=Casa") == ["A", "B"]
    assert titulos(cliente, "etiqueta=casa&estado=hecha") == ["B"]
    assert titulos(cliente, "etiqueta=nada") == []
    # El total cuenta lo filtrado, no toda la tabla.
    assert cliente.get("/tareas?etiqueta=casa&limit=1").json()["total"] == 2


def test_orden(cliente: TestClient, usuario_id: int) -> None:
    for titulo, prioridad in [("B", 1), ("C", 5), ("A", 5)]:
        crear(cliente, usuario_id, titulo, prioridad=prioridad)
    assert titulos(cliente, "") == ["B", "C", "A"]
    assert titulos(cliente, "orden=titulo") == ["A", "B", "C"]
    assert titulos(cliente, "orden=-titulo") == ["C", "B", "A"]
    # C y A empatan en prioridad: va primero la de menor id.
    assert titulos(cliente, "orden=-prioridad") == ["C", "A", "B"]


@pytest.mark.parametrize(
    "consulta",
    ["page=0", "limit=0", "limit=101", "orden=usuario_id", "estado=x", "page=abc"],
)
def test_consulta_invalida_da_422(cliente: TestClient, consulta: str) -> None:
    assert cliente.get(f"/tareas?{consulta}").status_code == 422


# --- Generales ---


def test_docs_disponible(cliente: TestClient) -> None:
    assert cliente.get("/docs").status_code == 200
    rutas = cliente.get("/openapi.json").json()["paths"]
    assert set(rutas) == {
        "/usuarios",
        "/usuarios/{usuario_id}",
        "/tareas",
        "/tareas/{tarea_id}",
    }


def test_la_base_real_no_se_toca(cliente: TestClient, usuario_id: int) -> None:
    antes = RUTA_BD.stat().st_mtime_ns if RUTA_BD.exists() else None
    crear(cliente, usuario_id, "Solo en memoria")
    despues = RUTA_BD.stat().st_mtime_ns if RUTA_BD.exists() else None
    assert antes == despues
