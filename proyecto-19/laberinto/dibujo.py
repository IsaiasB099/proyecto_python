"""Representación del laberinto como texto."""

from collections.abc import Iterable

from laberinto.mapa import Celda, Mapa

RUTA = "·"


def dibujar(mapa: Mapa, camino: Iterable[Celda] = ()) -> str:
    """Devuelve el laberinto con el camino marcado."""
    # Los str son inmutables: se pasa a listas para poder cambiar celdas,
    # y al ser una copia el mapa original queda intacto.
    matriz = [list(fila) for fila in mapa.filas]
    for fila, col in camino:
        # S y E se conservan para que se vea dónde empieza y termina.
        if (fila, col) not in (mapa.inicio, mapa.fin):
            matriz[fila][col] = RUTA
    return "\n".join("".join(fila) for fila in matriz)
