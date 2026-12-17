"""Transformación: de HTML a datos limpios. Funciones puras, sin red ni base."""

from dataclasses import dataclass
from datetime import datetime

from bs4 import BeautifulSoup, Tag


@dataclass(frozen=True)
class Cita:
    """Una cita con su autor y sus etiquetas."""

    texto: str
    autor: str
    autor_slug: str
    etiquetas: tuple[str, ...]


@dataclass(frozen=True)
class Autor:
    """La ficha de un autor."""

    slug: str
    nombre: str
    nacimiento: str
    lugar: str
    descripcion: str


def _buscar(nodo: Tag, selector: str) -> Tag:
    """Busca un elemento obligatorio."""
    encontrado = nodo.select_one(selector)
    if encontrado is None:
        raise ValueError(f"falta el elemento {selector!r}")
    return encontrado


def _texto(nodo: Tag, selector: str) -> str:
    """Texto de un elemento obligatorio, con los espacios normalizados."""
    return " ".join(_buscar(nodo, selector).get_text().split())


def transformar_pagina(html: str) -> list[Cita]:
    """Extrae las citas de una página del listado."""
    sopa = BeautifulSoup(html, "html.parser")
    bloques = sopa.select("div.quote")
    # Una página pasada del final es válida y está vacía. Cualquier otra sin
    # citas indica que cambió el HTML, y eso no debe pasar inadvertido.
    if not bloques and "No quotes found!" not in sopa.get_text():
        raise ValueError("la página no contiene citas reconocibles")
    return [_transformar_cita(bloque) for bloque in bloques]


def _transformar_cita(bloque: Tag) -> Cita:
    enlace = str(_buscar(bloque, 'a[href^="/author/"]')["href"])
    return Cita(
        texto=_texto(bloque, ".text").strip("“”"),
        autor=_texto(bloque, ".author"),
        autor_slug=enlace.rstrip("/").rsplit("/", 1)[-1],
        etiquetas=tuple(
            sorted({tag.get_text(strip=True) for tag in bloque.select("a.tag")})
        ),
    )


def transformar_autor(html: str, slug: str) -> Autor:
    """Extrae la ficha de un autor; la fecha queda en formato ISO."""
    sopa = BeautifulSoup(html, "html.parser")
    fecha = _texto(sopa, ".author-born-date")
    return Autor(
        slug=slug,
        nombre=_texto(sopa, ".author-title"),
        nacimiento=datetime.strptime(fecha, "%B %d, %Y").date().isoformat(),
        lugar=_texto(sopa, ".author-born-location").removeprefix("in "),
        descripcion=_texto(sopa, ".author-description"),
    )
