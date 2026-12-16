"""Pruebas del recorrido completo con un servidor simulado."""

import csv
import logging
from pathlib import Path

import pytest

from main import URL_PAGINA, main, recorrer_catalogo

ROBOTS = "https://books.toscrape.com/robots.txt"


@pytest.fixture
def paginas(html: bytes) -> dict[str, list]:
    """Catálogo de 3 páginas con 20 libros distintos en cada una."""
    html = html.replace(b"of 50", b"of 3")
    return {
        # Todas las fichas terminan en "/index.html": cambiar eso da URLs nuevas.
        URL_PAGINA.format(n): [html.replace(b"/index.html", b"/p%d.html" % n)]
        for n in (1, 2, 3)
    }


def test_recorre_todas_las_paginas(crear_cliente, paginas) -> None:
    cliente = crear_cliente(paginas)
    libros, fallidas = recorrer_catalogo(cliente)
    # 60 libros con títulos repetidos: solo la URL define un duplicado.
    assert len(libros) == 60
    assert fallidas == []
    assert cliente.sesion.pedidas == list(paginas)


def test_un_404_se_registra_y_continua(crear_cliente, paginas, caplog) -> None:
    paginas[URL_PAGINA.format(2)] = [404]
    with caplog.at_level(logging.ERROR):
        libros, fallidas = recorrer_catalogo(crear_cliente(paginas))
    assert len(libros) == 40
    assert fallidas == [2]
    assert "Página 2 omitida" in caplog.text
    assert "404" in caplog.text


def test_una_pagina_con_html_roto_no_detiene(crear_cliente, paginas) -> None:
    paginas[URL_PAGINA.format(2)] = [b"<html></html>"]
    libros, fallidas = recorrer_catalogo(crear_cliente(paginas))
    assert (len(libros), fallidas) == (40, [2])


def test_csv_sin_duplicados(crear_cliente, paginas, tmp_path: Path) -> None:
    paginas[URL_PAGINA.format(3)] = paginas[URL_PAGINA.format(1)]
    ruta = tmp_path / "salida.csv"
    assert main(crear_cliente(paginas), ruta) == 0
    with ruta.open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    assert list(filas[0]) == ["titulo", "precio", "valoracion", "disponibilidad", "url"]
    assert len(filas) == len({fila["url"] for fila in filas}) == 40


@pytest.mark.parametrize(
    "cambio",
    [
        {URL_PAGINA.format(1): [503]},
        {ROBOTS: [b"User-agent: *\nDisallow: /"]},
    ],
)
def test_error_fatal_conserva_el_csv_anterior(
    crear_cliente, paginas, tmp_path: Path, cambio
) -> None:
    ruta = tmp_path / "salida.csv"
    ruta.write_text("anterior", encoding="utf-8")
    assert main(crear_cliente(paginas | cambio), ruta) == 1
    assert ruta.read_text(encoding="utf-8") == "anterior"
