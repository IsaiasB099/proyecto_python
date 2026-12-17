"""Pruebas de las tres versiones, según los criterios de aceptación."""

import json
import logging
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import httpx
import pytest
from sitio import AUTORES, CITAS_POR_PAGINA, MODOS, PAGINAS, Sitio, correr

from etl import con_asyncio
from etl.cargar import guardar
from etl.extraer import Config
from etl.registro import FormatoJson

TOTAL_CITAS = PAGINAS * CITAS_POR_PAGINA


def volcar(ruta: Path) -> dict[str, list[tuple]]:
    """Todas las filas de todas las tablas, con sus id."""
    tablas = ("autores", "citas", "etiquetas", "cita_etiqueta")
    with closing(sqlite3.connect(ruta)) as conexion:
        return {
            tabla: sorted(conexion.execute(f"SELECT * FROM {tabla}"), key=repr)
            for tabla in tablas
        }


def contenido(ruta: Path) -> tuple[list[tuple], list[tuple]]:
    """Autores y citas sin los id, que dependen del orden de llegada."""
    with closing(sqlite3.connect(ruta)) as conexion:
        autores = conexion.execute("SELECT * FROM autores ORDER BY slug").fetchall()
        citas = conexion.execute(
            """
            SELECT c.texto, c.autor_slug, e.nombre
            FROM citas c
            LEFT JOIN cita_etiqueta ce ON ce.cita_id = c.id
            LEFT JOIN etiquetas e ON e.id = ce.etiqueta_id
            ORDER BY 1, 2, 3
            """
        ).fetchall()
    return autores, citas


@pytest.mark.parametrize("modo", MODOS)
def test_carga_todo_sin_pedidos_repetidos(tmp_path: Path, modo: str) -> None:
    sitio = Sitio()
    resumen = correr(modo, tmp_path / "etl.db", sitio)
    assert (resumen.citas, resumen.autores) == (TOTAL_CITAS, AUTORES)
    assert resumen.fallos == []
    assert len(sitio.pedidos) == len(set(sitio.pedidos)) == PAGINAS + AUTORES


@pytest.mark.parametrize("modo", MODOS)
def test_dos_ejecuciones_dejan_lo_mismo(tmp_path: Path, modo: str) -> None:
    ruta = tmp_path / "etl.db"
    correr(modo, ruta, Sitio())
    primera = volcar(ruta)
    correr(modo, ruta, Sitio())
    assert volcar(ruta) == primera
    assert len(primera["citas"]) == TOTAL_CITAS


def test_las_tres_versiones_coinciden(tmp_path: Path) -> None:
    for modo in MODOS:
        correr(modo, tmp_path / modo, Sitio())
    referencia = contenido(tmp_path / "secuencial")
    assert contenido(tmp_path / "hilos") == referencia
    assert contenido(tmp_path / "asyncio") == referencia


@pytest.mark.parametrize("modo", MODOS)
@pytest.mark.parametrize("falla", [500, httpx.ReadTimeout("sin respuesta")])
def test_un_fallo_se_registra_y_el_resto_continua(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
    modo: str,
    falla: int | Exception,
) -> None:
    ruta = tmp_path / "etl.db"
    rutas_rotas = {"/page/2/", "/author/a0/"}
    with caplog.at_level(logging.ERROR, logger="etl"):
        resumen = correr(modo, ruta, Sitio(fallas=dict.fromkeys(rutas_rotas, falla)))

    assert {fallo.ruta for fallo in resumen.fallos} == rutas_rotas
    assert {registro.datos["ruta"] for registro in caplog.records} == rutas_rotas
    assert resumen.citas == TOTAL_CITAS - CITAS_POR_PAGINA
    # El autor sin ficha igual existe, porque sus citas lo necesitan.
    autores, _ = contenido(ruta)
    assert ("a0", "a0 (cita)", None, None, None) in autores


@pytest.mark.parametrize("modo", MODOS)
def test_un_fallo_posterior_no_borra_lo_cargado(tmp_path: Path, modo: str) -> None:
    ruta = tmp_path / "etl.db"
    correr(modo, ruta, Sitio())
    antes = volcar(ruta)
    correr(modo, ruta, Sitio(fallas={"/author/a0/": 500, "/page/1/": 500}))
    assert volcar(ruta) == antes


@pytest.mark.parametrize("modo", MODOS)
def test_un_error_de_carga_no_detiene_el_resto(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, modo: str
) -> None:
    modulo = modo if modo == "secuencial" else f"con_{modo}"

    def guardar_con_falla(conexion: sqlite3.Connection, elemento: object) -> None:
        if getattr(elemento, "slug", None) == "a1":
            raise sqlite3.OperationalError("disco lleno")
        guardar(conexion, elemento)  # type: ignore[arg-type]

    monkeypatch.setattr(f"etl.{modulo}.guardar", guardar_con_falla)
    resumen = correr(modo, tmp_path / "etl.db", Sitio())
    assert [fallo.ruta for fallo in resumen.fallos] == ["/author/a1/"]
    assert resumen.autores == AUTORES - 1


@pytest.mark.parametrize("modo", ["hilos", "asyncio"])
def test_respeta_el_limite_de_concurrencia(tmp_path: Path, modo: str) -> None:
    sitio = Sitio(latencia=0.02)
    correr(modo, tmp_path / "etl.db", sitio, Config(paginas=PAGINAS, concurrencia=2))
    assert sitio.maximo_simultaneo == 2


def test_las_concurrentes_son_mas_rapidas(tmp_path: Path) -> None:
    tiempos = {}
    for modo in MODOS:
        inicio = time.perf_counter()
        correr(modo, tmp_path / modo, Sitio(latencia=0.1))
        tiempos[modo] = time.perf_counter() - inicio
    assert tiempos["hilos"] < tiempos["secuencial"]
    assert tiempos["asyncio"] < tiempos["secuencial"]


@pytest.mark.asyncio
async def test_asyncio_se_puede_usar_desde_otro_bucle(tmp_path: Path) -> None:
    resumen = await con_asyncio.ejecutar_async(
        tmp_path / "etl.db",
        Config(paginas=PAGINAS),
        httpx.MockTransport(Sitio().atender_async),
    )
    assert resumen.citas == TOTAL_CITAS


def test_el_log_es_json() -> None:
    registro = logging.makeLogRecord(
        {"msg": "fallo", "levelname": "ERROR", "datos": {"ruta": "/page/1/"}}
    )
    evento = json.loads(FormatoJson().format(registro))
    assert (evento["nivel"], evento["evento"]) == ("ERROR", "fallo")
    assert evento["ruta"] == "/page/1/"
