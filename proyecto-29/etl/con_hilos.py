"""Versión con hilos: varios productores descargan y un consumidor escribe."""

import sqlite3
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from pathlib import Path
from queue import Queue

import httpx

from etl.cargar import Elemento, abrir, guardar
from etl.extraer import URL_BASE, Config, descargar, ruta_autor, ruta_pagina
from etl.registro import Resumen
from etl.transformar import transformar_autor, transformar_pagina

# None es el centinela que avisa al consumidor que no llegará nada más.
Cola = Queue[tuple[str, Elemento] | None]


def ejecutar(
    ruta_db: Path,
    config: Config = Config(),
    transporte: httpx.BaseTransport | None = None,
) -> Resumen:
    """Corre el pipeline completo. El transporte se inyecta en las pruebas."""
    resumen = Resumen("hilos")
    cola: Cola = Queue()

    with (
        abrir(ruta_db) as conexion,
        httpx.Client(
            base_url=URL_BASE, timeout=config.timeout, transport=transporte
        ) as cliente,
        ThreadPoolExecutor(1, thread_name_prefix="escritor") as escritor,
    ):
        consumidor = escritor.submit(_consumir, conexion, cola, resumen)
        try:
            _producir_todo(cliente, config, cola, resumen)
        finally:
            # Sin el centinela, el consumidor esperaría para siempre.
            cola.put(None)
        # result() relanza un error del consumidor, que si no se perdería.
        consumidor.result()
    return resumen


def _producir_todo(
    cliente: httpx.Client, config: Config, cola: Cola, resumen: Resumen
) -> None:
    """Reparte las descargas entre los hilos."""
    vistos: set[str] = set()
    with ThreadPoolExecutor(config.concurrencia, thread_name_prefix="web") as hilos:
        pendientes: set[Future[set[str]]] = {
            hilos.submit(_producir_pagina, cliente, numero, cola, resumen)
            for numero in range(1, config.paginas + 1)
        }
        # Cada página terminada descubre autores, que se encolan enseguida en
        # vez de esperar al resto. `vistos` no necesita candado: solo lo toca
        # este hilo.
        while pendientes:
            hechas, pendientes = wait(pendientes, return_when=FIRST_COMPLETED)
            for futuro in hechas:
                nuevos = futuro.result() - vistos
                vistos |= nuevos
                pendientes |= {
                    hilos.submit(_producir_autor, cliente, slug, cola, resumen)
                    for slug in nuevos
                }


def _producir_pagina(
    cliente: httpx.Client, numero: int, cola: Cola, resumen: Resumen
) -> set[str]:
    """Encola las citas de una página y devuelve los autores que aparecen."""
    ruta = ruta_pagina(numero)
    # Frontera de aislamiento: un error afecta solo a esta petición.
    try:
        citas = transformar_pagina(descargar(cliente, ruta))
    except Exception as error:
        resumen.anotar_fallo(ruta, error)
        return set()
    cola.put((ruta, citas))
    return {cita.autor_slug for cita in citas}


def _producir_autor(
    cliente: httpx.Client, slug: str, cola: Cola, resumen: Resumen
) -> set[str]:
    """Encola la ficha de un autor; una ficha no descubre autores nuevos."""
    ruta = ruta_autor(slug)
    try:
        autor = transformar_autor(descargar(cliente, ruta), slug)
    except Exception as error:
        resumen.anotar_fallo(ruta, error)
    else:
        cola.put((ruta, autor))
    return set()


def _consumir(conexion: sqlite3.Connection, cola: Cola, resumen: Resumen) -> None:
    """Escribe lo que llega a la cola hasta recibir el centinela."""
    # SQLite admite un solo escritor a la vez: un hilo dedicado evita que los
    # demás compitan por el bloqueo de la base.
    while (mensaje := cola.get()) is not None:
        ruta, elemento = mensaje
        try:
            guardar(conexion, elemento)
        except Exception as error:
            resumen.anotar_fallo(ruta, error)
        else:
            resumen.anotar_carga(ruta, elemento)
