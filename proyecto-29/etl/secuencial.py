"""Versión secuencial: una petición a la vez. Es la referencia del benchmark."""

import sqlite3
from pathlib import Path

import httpx

from etl.cargar import Elemento, abrir, guardar
from etl.extraer import URL_BASE, Config, descargar, ruta_autor, ruta_pagina
from etl.registro import Resumen
from etl.transformar import transformar_autor, transformar_pagina


def ejecutar(
    ruta_db: Path,
    config: Config = Config(),
    transporte: httpx.BaseTransport | None = None,
) -> Resumen:
    """Corre el pipeline completo. El transporte se inyecta en las pruebas."""
    resumen = Resumen("secuencial")
    # Un dict y no un set: conserva el orden de aparición.
    slugs: dict[str, None] = {}

    with (
        abrir(ruta_db) as conexion,
        httpx.Client(
            base_url=URL_BASE, timeout=config.timeout, transport=transporte
        ) as cliente,
    ):
        for numero in range(1, config.paginas + 1):
            ruta = ruta_pagina(numero)
            # Se atrapa Exception porque esta es la frontera de aislamiento:
            # ningún error de una petición debe detener a las demás.
            try:
                citas = transformar_pagina(descargar(cliente, ruta))
            except Exception as error:
                resumen.anotar_fallo(ruta, error)
                continue
            slugs.update(dict.fromkeys(cita.autor_slug for cita in citas))
            _cargar(conexion, resumen, ruta, citas)

        for slug in slugs:
            ruta = ruta_autor(slug)
            try:
                autor = transformar_autor(descargar(cliente, ruta), slug)
            except Exception as error:
                resumen.anotar_fallo(ruta, error)
                continue
            _cargar(conexion, resumen, ruta, autor)
    return resumen


def _cargar(
    conexion: sqlite3.Connection, resumen: Resumen, ruta: str, elemento: Elemento
) -> None:
    try:
        guardar(conexion, elemento)
    except Exception as error:
        resumen.anotar_fallo(ruta, error)
    else:
        resumen.anotar_carga(ruta, elemento)
