"""Pruebas de la regex y del generador de registros."""

from datetime import datetime, timedelta, timezone
from itertools import islice, repeat
from pathlib import Path

import pytest

from parser import Registro, leer_log, parsear_linea, parsear_lineas

VALIDA = '192.0.2.1 - - [16/Dec/2026:14:03:21 -0300] "GET /a?b=1 HTTP/1.1" 200 512'


def test_extrae_todos_los_campos() -> None:
    zona = timezone(timedelta(hours=-3))
    assert parsear_linea(VALIDA) == Registro(
        ip="192.0.2.1",
        fecha=datetime(2026, 12, 16, 14, 3, 21, tzinfo=zona),
        metodo="GET",
        ruta="/a?b=1",
        estado=200,
    )


@pytest.mark.parametrize(
    "linea",
    [
        VALIDA + "\n",
        VALIDA.replace("512", "-"),
        VALIDA.replace("- -", "- ana"),
        VALIDA.replace("192.0.2.1", "2001:db8::1"),
        VALIDA + ' "https://example.com/" "Mozilla/5.0 (X11)"',
        VALIDA + r' "-" "agente \"raro\""',
    ],
)
def test_lineas_validas(linea: str) -> None:
    assert parsear_linea(linea) is not None


@pytest.mark.parametrize(
    "linea",
    [
        "cualquier cosa",
        VALIDA[:60],
        VALIDA + " sobra",
        "basura " + VALIDA,
        VALIDA.replace("192.0.2.1", "999.1.1.1"),
        VALIDA.replace("16/Dec", "31/Feb"),
        VALIDA.replace(":14:", ":25:"),
        VALIDA.replace(" 200 ", " 999 "),
        VALIDA.replace(" 200 ", " abc "),
        VALIDA.replace("GET /a?b=1 HTTP/1.1", "-"),
    ],
)
def test_lineas_invalidas(linea: str) -> None:
    assert parsear_linea(linea) is None


def test_las_vacias_se_saltean_y_las_invalidas_son_none() -> None:
    resultados = list(parsear_lineas(["\n", VALIDA, "  \n", "mala\n"]))
    assert resultados == [parsear_linea(VALIDA), None]


def test_el_generador_es_perezoso() -> None:
    # Con una fuente infinita, solo termina si no intenta leerla entera.
    assert len(list(islice(parsear_lineas(repeat(VALIDA)), 3))) == 3


def test_log_vacio(tmp_path: Path) -> None:
    ruta = tmp_path / "vacio.log"
    ruta.touch()
    assert list(leer_log(ruta)) == []


def test_bytes_invalidos_no_cortan_la_lectura(tmp_path: Path) -> None:
    ruta = tmp_path / "bytes.log"
    ruta.write_bytes(b"\xff\xfe\n" + VALIDA.encode() + b"\n")
    assert list(leer_log(ruta)) == [None, parsear_linea(VALIDA)]
