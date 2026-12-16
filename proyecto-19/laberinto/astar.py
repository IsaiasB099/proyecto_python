"""Búsqueda A* con distancia Manhattan."""

import heapq

from laberinto.mapa import Celda, Mapa, Resultado, reconstruir_camino


def distancia_manhattan(a: Celda, b: Celda) -> int:
    """Pasos entre dos celdas si no hubiera paredes."""
    # Sin diagonales nunca sobreestima el costo real, y esa es la condición
    # para que A* garantice el camino mínimo.
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def buscar_astar(mapa: Mapa) -> Resultado:
    """Encuentra un camino mínimo priorizando las celdas más prometedoras."""
    h_inicio = distancia_manhattan(mapa.inicio, mapa.fin)
    # Cada entrada es (f, h, celda), con f = pasos dados + h. Poner h segundo
    # desempata a favor de la celda más cercana a la meta.
    heap: list[tuple[int, int, Celda]] = [(h_inicio, h_inicio, mapa.inicio)]
    costos: dict[Celda, int] = {mapa.inicio: 0}
    previos: dict[Celda, Celda | None] = {mapa.inicio: None}
    cerradas: set[Celda] = set()

    while heap:
        _, _, actual = heapq.heappop(heap)
        # heapq no permite actualizar prioridades: si una celda mejora se
        # agrega de nuevo, y acá se descarta la entrada vieja.
        if actual in cerradas:
            continue
        cerradas.add(actual)
        if actual == mapa.fin:
            return Resultado(reconstruir_camino(previos, actual), len(cerradas))
        for vecina in mapa.vecinos(actual):
            costo = costos[actual] + 1
            if vecina not in costos or costo < costos[vecina]:
                costos[vecina] = costo
                previos[vecina] = actual
                h = distancia_manhattan(vecina, mapa.fin)
                heapq.heappush(heap, (costo + h, h, vecina))

    return Resultado(None, len(cerradas))
