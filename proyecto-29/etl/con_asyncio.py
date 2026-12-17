"""Versión con asyncio: un solo hilo alterna entre descargas en espera."""

import asyncio
import sqlite3
from pathlib import Path

import httpx

from etl.cargar import Elemento, abrir, guardar
from etl.extraer import URL_BASE, Config, descargar_async, ruta_autor, ruta_pagina
from etl.registro import Resumen
from etl.transformar import transformar_autor, transformar_pagina

# None es el centinela que avisa al consumidor que no llegará nada más.
Cola = asyncio.Queue[tuple[str, Elemento] | None]


def ejecutar(
    ruta_db: Path,
    config: Config = Config(),
    transporte: httpx.AsyncBaseTransport | None = None,
) -> Resumen:
    """Entrada síncrona, con la misma firma que las otras versiones."""
    return asyncio.run(ejecutar_async(ruta_db, config, transporte))


async def ejecutar_async(
    ruta_db: Path,
    config: Config = Config(),
    transporte: httpx.AsyncBaseTransport | None = None,
) -> Resumen:
    """Corre el pipeline completo. El transporte se inyecta en las pruebas."""
    resumen = Resumen("asyncio")
    cola: Cola = asyncio.Queue()

    with abrir(ruta_db) as conexion:
        async with (
            httpx.AsyncClient(
                base_url=URL_BASE, timeout=config.timeout, transport=transporte
            ) as cliente,
            asyncio.TaskGroup() as consumidor,
        ):
            consumidor.create_task(_consumir(conexion, cola, resumen))
            productor = _Productor(cliente, config, cola, resumen)
            await productor.producir_todo()
            await cola.put(None)
    return resumen


class _Productor:
    """Descarga páginas y fichas, con un tope de peticiones simultáneas."""

    def __init__(
        self,
        cliente: httpx.AsyncClient,
        config: Config,
        cola: Cola,
        resumen: Resumen,
    ) -> None:
        self._cliente = cliente
        self._paginas = config.paginas
        self._cola = cola
        self._resumen = resumen
        self._semaforo = asyncio.Semaphore(config.concurrencia)
        # Sin candado: entre dos `await` ninguna otra tarea puede intervenir.
        self._vistos: set[str] = set()

    async def producir_todo(self) -> None:
        """Lanza las páginas; cada una lanza a su vez sus autores."""
        # TaskGroup espera también a las tareas que se agregan por el camino.
        async with asyncio.TaskGroup() as grupo:
            for numero in range(1, self._paginas + 1):
                grupo.create_task(self._producir_pagina(numero, grupo))

    async def _descargar(self, ruta: str) -> str:
        async with self._semaforo:
            return await descargar_async(self._cliente, ruta)

    async def _producir_pagina(self, numero: int, grupo: asyncio.TaskGroup) -> None:
        ruta = ruta_pagina(numero)
        # Frontera de aislamiento. Además, una excepción que saliera de aquí
        # haría que TaskGroup cancelara todas las demás tareas.
        try:
            citas = transformar_pagina(await self._descargar(ruta))
        except Exception as error:
            self._resumen.anotar_fallo(ruta, error)
            return
        await self._cola.put((ruta, citas))
        nuevos = {cita.autor_slug for cita in citas} - self._vistos
        self._vistos |= nuevos
        for slug in nuevos:
            grupo.create_task(self._producir_autor(slug))

    async def _producir_autor(self, slug: str) -> None:
        ruta = ruta_autor(slug)
        try:
            autor = transformar_autor(await self._descargar(ruta), slug)
        except Exception as error:
            self._resumen.anotar_fallo(ruta, error)
            return
        await self._cola.put((ruta, autor))


async def _consumir(conexion: sqlite3.Connection, cola: Cola, resumen: Resumen) -> None:
    """Escribe lo que llega a la cola hasta recibir el centinela."""
    while (mensaje := await cola.get()) is not None:
        ruta, elemento = mensaje
        try:
            # sqlite3 bloquea: en otro hilo, las descargas siguen avanzando.
            await asyncio.to_thread(guardar, conexion, elemento)
        except Exception as error:
            resumen.anotar_fallo(ruta, error)
        else:
            resumen.anotar_carga(ruta, elemento)
