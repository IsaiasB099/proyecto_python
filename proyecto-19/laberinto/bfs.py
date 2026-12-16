"""Búsqueda en anchura (BFS)."""

from collections import deque

from laberinto.mapa import Celda, Mapa, Resultado, reconstruir_camino


def buscar_bfs(mapa: Mapa) -> Resultado:
    """Encuentra un camino mínimo explorando por capas de distancia."""
    # deque y no list: sacar del frente de una lista es O(n).
    cola: deque[Celda] = deque([mapa.inicio])
    # Cumple dos funciones: marca lo visitado y recuerda de dónde se llegó.
    previos: dict[Celda, Celda | None] = {mapa.inicio: None}
    explorados = 0

    while cola:
        actual = cola.popleft()
        explorados += 1
        if actual == mapa.fin:
            return Resultado(reconstruir_camino(previos, actual), explorados)
        for vecina in mapa.vecinos(actual):
            # Se marca al encolar, no al sacar, para no encolar repetidas.
            # La primera llegada ya es la más corta porque se avanza por capas.
            if vecina not in previos:
                previos[vecina] = actual
                cola.append(vecina)

    return Resultado(None, explorados)
