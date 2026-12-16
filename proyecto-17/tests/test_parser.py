"""Pruebas del parser con HTML guardado."""

from decimal import Decimal

import pytest

from scraper.parser import ErrorParseo, Libro, extraer_libros, extraer_total_paginas

URL = "https://books.toscrape.com/catalogue/page-2.html"


def test_extrae_todos_los_campos(html: bytes) -> None:
    libros = extraer_libros(html, URL)
    assert len(libros) == 20
    assert libros[0] == Libro(
        titulo="In Her Wake",
        precio=Decimal("12.84"),
        valoracion=1,
        disponibilidad="In stock",
        url="https://books.toscrape.com/catalogue/in-her-wake_980/index.html",
    )


def test_usa_el_titulo_completo(html: bytes) -> None:
    assert b"...</a></h3>" in html  # El texto visible sí viene cortado.
    assert not any(l.titulo.endswith("...") for l in extraer_libros(html, URL))


def test_total_de_paginas(html: bytes) -> None:
    assert extraer_total_paginas(html) == 50


@pytest.mark.parametrize(
    ("original", "cambiado"),
    [
        (b"product_pod", b"otra_clase"),
        (b"price_color", b"otra_clase"),
        ("£".encode(), b"USD "),
        (b"star-rating One", b"star-rating Zero"),
    ],
)
def test_html_inesperado_es_un_error(
    html: bytes, original: bytes, cambiado: bytes
) -> None:
    with pytest.raises(ErrorParseo):
        extraer_libros(html.replace(original, cambiado), URL)


def test_sin_paginacion_es_un_error() -> None:
    with pytest.raises(ErrorParseo):
        extraer_total_paginas("<html></html>")
