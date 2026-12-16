"""Extrae los datos del HTML. No usa la red, así se prueba con archivos."""

import re
from dataclasses import dataclass
from decimal import Decimal
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

# El sitio guarda la valoración como clase CSS: <p class="star-rating Three">.
VALORACIONES = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class ErrorParseo(Exception):
    """El HTML no tiene la estructura esperada."""


@dataclass(frozen=True)
class Libro:
    """Un libro del catálogo."""

    titulo: str
    precio: Decimal  # En libras; Decimal evita los redondeos de float.
    valoracion: int
    disponibilidad: str
    url: str


def extraer_libros(html: bytes | str, url_pagina: str) -> list[Libro]:
    """Devuelve los libros de una página del catálogo."""
    articulos = _sopa(html).select("article.product_pod")
    # Una página del catálogo siempre trae libros. Devolver una lista vacía
    # escondería un cambio en el diseño del sitio.
    if not articulos:
        raise ErrorParseo("La página no contiene libros.")
    return [_extraer_libro(articulo, url_pagina) for articulo in articulos]


def extraer_total_paginas(html: bytes | str) -> int:
    """Lee el total de páginas del texto "Page 1 of 50"."""
    texto = _elegir(_sopa(html), "li.current").get_text()
    coincidencia = re.search(r"Page\s+\d+\s+of\s+(\d+)", texto)
    if coincidencia is None:
        raise ErrorParseo(f"Paginación inesperada: {texto.strip()!r}")
    return int(coincidencia.group(1))


def _sopa(html: bytes | str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def _extraer_libro(articulo: Tag, url_pagina: str) -> Libro:
    enlace = _elegir(articulo, "h3 a[title][href]")
    return Libro(
        # El texto visible viene cortado con "..."; el atributo, completo.
        titulo=str(enlace["title"]).strip(),
        precio=_extraer_precio(articulo),
        valoracion=_extraer_valoracion(articulo),
        disponibilidad=_elegir(articulo, ".availability").get_text(strip=True),
        url=urljoin(url_pagina, str(enlace["href"])),
    )


def _extraer_precio(articulo: Tag) -> Decimal:
    texto = _elegir(articulo, ".price_color").get_text(strip=True)
    coincidencia = re.fullmatch(r"£(\d+\.\d{2})", texto)
    if coincidencia is None:
        raise ErrorParseo(f"Precio inesperado: {texto!r}")
    return Decimal(coincidencia.group(1))


def _extraer_valoracion(articulo: Tag) -> int:
    clases = _elegir(articulo, "p.star-rating").get_attribute_list("class")
    for clase in clases:
        if clase in VALORACIONES:
            return VALORACIONES[clase]
    raise ErrorParseo(f"Valoración inesperada: {clases}")


def _elegir(nodo: Tag, selector: str) -> Tag:
    """Como select_one, pero falla con un mensaje claro si no hay resultado."""
    encontrado = nodo.select_one(selector)
    if encontrado is None:
        raise ErrorParseo(f"No se encontró {selector!r}.")
    return encontrado
