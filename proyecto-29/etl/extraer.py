"""Extracción: descarga de páginas, en versión síncrona y asíncrona."""

from dataclasses import dataclass

import httpx

URL_BASE = "https://quotes.toscrape.com"


@dataclass(frozen=True)
class Config:
    """Parámetros compartidos por las tres versiones."""

    paginas: int = 10
    # Límite de peticiones simultáneas: sin él, la versión más rápida sería
    # también la que más castiga al sitio.
    concurrencia: int = 8
    timeout: float = 10.0


def ruta_pagina(numero: int) -> str:
    """Ruta de una página del listado de citas."""
    return f"/page/{numero}/"


def ruta_autor(slug: str) -> str:
    """Ruta de la ficha de un autor."""
    # El sitio enlaza sin la barra final y responde con una redirección;
    # agregarla ahorra una petición por autor.
    return f"/author/{slug}/"


def descargar(cliente: httpx.Client, ruta: str) -> str:
    """Devuelve el HTML de una ruta; lanza httpx.HTTPError si falla."""
    respuesta = cliente.get(ruta)
    respuesta.raise_for_status()
    return respuesta.text


async def descargar_async(cliente: httpx.AsyncClient, ruta: str) -> str:
    """Igual que descargar(), sin bloquear el bucle de eventos."""
    respuesta = await cliente.get(ruta)
    respuesta.raise_for_status()
    return respuesta.text
