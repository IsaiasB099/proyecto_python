"""Sitio falso: responde como quotes.toscrape.com, sin usar la red."""

import asyncio
import threading
import time
from pathlib import Path

import httpx

from etl import con_asyncio, con_hilos, secuencial
from etl.extraer import Config
from etl.registro import Resumen

PAGINAS = 3
CITAS_POR_PAGINA = 4
AUTORES = 6
MODOS = ("secuencial", "hilos", "asyncio")


def html_cita(texto: str, slug: str, etiquetas: tuple[str, ...]) -> str:
    """HTML de una cita, con la forma del sitio real."""
    tags = "".join(f'<a class="tag" href="/tag/{t}/">{t}</a>' for t in etiquetas)
    return (
        f'<div class="quote"><span class="text">“{texto}”</span>'
        f'<span>by <small class="author">{slug} (cita)</small>'
        f'<a href="/author/{slug}">(about)</a></span>'
        f'<div class="tags">{tags}</div></div>'
    )


def html_autor(nombre: str) -> str:
    """HTML de la ficha de un autor."""
    return (
        f'<h3 class="author-title">{nombre}</h3>'
        '<span class="author-born-date">March 14, 1879</span>'
        '<span class="author-born-location">in Ulm, Germany</span>'
        '<div class="author-description">\n  Físico  alemán.\n</div>'
    )


class Sitio:
    """Sirve páginas y fichas; puede fallar en las rutas que se indiquen."""

    def __init__(
        self,
        fallas: dict[str, int | Exception] | None = None,
        latencia: float = 0,
    ) -> None:
        self.fallas = fallas or {}
        self.latencia = latencia
        self.pedidos: list[str] = []
        self.maximo_simultaneo = 0
        self._activos = 0
        self._candado = threading.Lock()

    def _entrar(self, request: httpx.Request) -> None:
        with self._candado:
            self.pedidos.append(request.url.path)
            self._activos += 1
            self.maximo_simultaneo = max(self.maximo_simultaneo, self._activos)

    def _salir(self) -> None:
        with self._candado:
            self._activos -= 1

    def _responder(self, request: httpx.Request) -> httpx.Response:
        ruta = request.url.path
        falla = self.fallas.get(ruta)
        if isinstance(falla, Exception):
            raise falla
        if falla is not None:
            return httpx.Response(falla)
        _, tipo, clave, _ = ruta.split("/")
        if tipo == "author":
            return httpx.Response(200, text=html_autor(f"Autor {clave}"))
        numero = int(clave)
        if numero > PAGINAS:
            return httpx.Response(200, text="No quotes found!")
        desde = (numero - 1) * CITAS_POR_PAGINA
        cuerpo = "".join(
            # Los autores se repiten entre páginas, como en el sitio real.
            html_cita(f"Cita {i}", f"a{i % AUTORES}", ("vida", f"t{i % 2}"))
            for i in range(desde, desde + CITAS_POR_PAGINA)
        )
        return httpx.Response(200, text=cuerpo)

    def atender(self, request: httpx.Request) -> httpx.Response:
        """Atiende una petición síncrona."""
        self._entrar(request)
        try:
            time.sleep(self.latencia)
            return self._responder(request)
        finally:
            self._salir()

    async def atender_async(self, request: httpx.Request) -> httpx.Response:
        """Atiende una petición asíncrona, sin bloquear el bucle."""
        self._entrar(request)
        try:
            await asyncio.sleep(self.latencia)
            return self._responder(request)
        finally:
            self._salir()


def correr(
    modo: str, ruta_db: Path, sitio: Sitio, config: Config = Config(paginas=PAGINAS)
) -> Resumen:
    """Ejecuta una versión del pipeline contra el sitio falso."""
    if modo == "asyncio":
        return con_asyncio.ejecutar(
            ruta_db, config, httpx.MockTransport(sitio.atender_async)
        )
    modulo = secuencial if modo == "secuencial" else con_hilos
    return modulo.ejecutar(ruta_db, config, httpx.MockTransport(sitio.atender))
