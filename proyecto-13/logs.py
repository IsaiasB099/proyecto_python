"""Punto de entrada del analizador de logs."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from estadisticas import Estadisticas, calcular
from parser import leer_log

TOP_POR_DEFECTO = 10


def entero_positivo(texto: str) -> int:
    """Valida que un argumento sea un entero mayor o igual a 1."""
    try:
        numero = int(texto)
    except ValueError:
        numero = 0
    if numero < 1:
        raise argparse.ArgumentTypeError(
            f"debe ser un entero mayor o igual a 1: {texto!r}"
        )
    return numero


def crear_parser() -> argparse.ArgumentParser:
    """Define los argumentos del programa."""
    parser = argparse.ArgumentParser(
        prog="logs.py", description="Resume el log de un servidor web."
    )
    parser.add_argument("archivo", type=Path, help="log a analizar")
    parser.add_argument(
        "--top",
        type=entero_positivo,
        default=TOP_POR_DEFECTO,
        metavar="N",
        help="cantidad de IPs a mostrar (por defecto: %(default)s)",
    )
    return parser


def formatear_seccion(titulo: str, filas: Sequence[tuple[str, int]]) -> str:
    """Arma una sección del reporte con las columnas alineadas."""
    if not filas:
        return f"{titulo}\n  (sin datos)"
    ancho = max(len(nombre) for nombre, _ in filas)
    lineas = [f"  {nombre:<{ancho}}  {conteo:>8}" for nombre, conteo in filas]
    return "\n".join([titulo, *lineas])


def formatear_reporte(estadisticas: Estadisticas, top: int) -> str:
    """Convierte las estadísticas en el texto que ve el usuario."""
    horas = [
        (f"{hora:%Y-%m-%d %H}:00", conteo)
        for hora, conteo in sorted(estadisticas.errores_por_hora.items())
    ]
    estados = [
        (str(estado), conteo)
        for estado, conteo in sorted(estadisticas.por_estado.items())
    ]
    return "\n\n".join(
        [
            f"Líneas válidas: {estadisticas.validas}\n"
            f"Líneas mal formadas (omitidas): {estadisticas.omitidas}",
            formatear_seccion(f"Top {top} de IPs", estadisticas.top_ips(top)),
            formatear_seccion("Errores por hora (4xx y 5xx)", horas),
            formatear_seccion("Códigos de estado", estados),
        ]
    )


def main(argumentos: Sequence[str] | None = None) -> int:
    """Ejecuta el programa. Devuelve el código de salida."""
    parser = crear_parser()
    args = parser.parse_args(argumentos)
    try:
        # El archivo recién se abre cuando calcular() consume el generador.
        estadisticas = calcular(leer_log(args.archivo))
    except OSError as error:
        parser.error(f"no se pudo leer {args.archivo}: {error.strerror}")
    print(formatear_reporte(estadisticas, args.top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
