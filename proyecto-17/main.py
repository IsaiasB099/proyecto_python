"""Descarga el catálogo de books.toscrape.com y lo guarda en un CSV."""

import csv
import logging
import sys
from collections.abc import Iterable
from dataclasses import asdict, fields
from pathlib import Path

from scraper.cliente import Cliente, ErrorDescarga
from scraper.parser import ErrorParseo, Libro, extraer_libros, extraer_total_paginas

URL_PAGINA = "https://books.toscrape.com/catalogue/page-{}.html"
RUTA_SALIDA = Path(__file__).parent / "data" / "salida.csv"

logger = logging.getLogger(__name__)


def recorrer_catalogo(cliente: Cliente) -> tuple[list[Libro], list[int]]:
    """Devuelve los libros sin duplicados y las páginas que fallaron."""
    # Sin la primera página no se sabe cuántas hay: su error sí debe cortar.
    html = cliente.obtener(URL_PAGINA.format(1))
    total = extraer_total_paginas(html)

    # La clave es la URL porque dos libros distintos pueden llamarse igual.
    libros: dict[str, Libro] = {}
    fallidas: list[int] = []
    for numero in range(1, total + 1):
        url = URL_PAGINA.format(numero)
        try:
            if numero > 1:
                html = cliente.obtener(url)
            nuevos = extraer_libros(html, url)
        except (ErrorDescarga, ErrorParseo) as error:
            logger.error("Página %d omitida: %s", numero, error)
            fallidas.append(numero)
            continue
        for libro in nuevos:
            libros.setdefault(libro.url, libro)
        logger.info("Página %d de %d: %d libros", numero, total, len(nuevos))
    return list(libros.values()), fallidas


def guardar_csv(libros: Iterable[Libro], ruta: Path) -> None:
    """Escribe los libros en un CSV con encabezado."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    # newline="" deja los saltos de línea en manos del módulo csv.
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, [campo.name for campo in fields(Libro)])
        escritor.writeheader()
        escritor.writerows(asdict(libro) for libro in libros)


def main(cliente: Cliente | None = None, ruta: Path = RUTA_SALIDA) -> int:
    """Ejecuta el scraper y devuelve el código de salida."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    cliente = cliente or Cliente()
    try:
        if not cliente.permite(URL_PAGINA.format(1)):
            logger.error("robots.txt no permite recorrer el catálogo.")
            return 1
        libros, fallidas = recorrer_catalogo(cliente)
    except (ErrorDescarga, ErrorParseo) as error:
        logger.error("No se pudo iniciar el recorrido: %s", error)
        return 1

    # No pisar un CSV anterior bueno con uno vacío.
    if not libros:
        logger.error("No se obtuvo ningún libro; no se modifica el CSV.")
        return 1

    guardar_csv(libros, ruta)
    print(f"\n{len(libros)} libros guardados en {ruta}")
    if fallidas:
        print(f"Páginas que faltan: {', '.join(map(str, fallidas))}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrumpido: no se guardó nada.")
        sys.exit(130)
