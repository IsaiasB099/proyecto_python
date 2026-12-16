"""Compara BFS y A* sobre un laberinto leído de un archivo."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from laberinto.astar import buscar_astar
from laberinto.bfs import buscar_bfs
from laberinto.dibujo import dibujar
from laberinto.mapa import ErrorMapa, Mapa

# Relativa a este archivo para que funcione desde cualquier carpeta.
LABERINTO_POR_DEFECTO = Path(__file__).parent / "laberintos" / "simple.txt"


def main(argv: Sequence[str] | None = None) -> int:
    """Ejecuta el programa y devuelve el código de salida."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "archivo",
        nargs="?",
        type=Path,
        default=LABERINTO_POR_DEFECTO,
        help="laberinto en .txt (por defecto: laberintos/simple.txt)",
    )
    args = parser.parse_args(argv)

    try:
        mapa = Mapa.desde_archivo(args.archivo)
    except ErrorMapa as error:
        print(f"Laberinto inválido: {error}", file=sys.stderr)
        return 1
    except (OSError, UnicodeDecodeError) as error:
        print(f"No se pudo leer {args.archivo}: {error}", file=sys.stderr)
        return 1

    resultados = {"BFS": buscar_bfs(mapa), "A*": buscar_astar(mapa)}

    for nombre, resultado in resultados.items():
        print(f"{nombre}:")
        if resultado.camino is None:
            print("no hay camino")
        else:
            print(dibujar(mapa, resultado.camino))
        print()

    print(f"{'Algoritmo':<10}{'Longitud':>10}{'Explorados':>12}")
    for nombre, resultado in resultados.items():
        longitud = "-" if resultado.longitud is None else resultado.longitud
        print(f"{nombre:<10}{longitud:>10}{resultado.explorados:>12}")
    # Que no haya ruta es una respuesta válida, no un error del programa.
    return 0


if __name__ == "__main__":
    sys.exit(main())
