"""IA que elige su jugada con el algoritmo minimax."""

from tres_en_raya.tablero import Casilla, Tablero, rival

# Puntaje ya calculado de cada posición. No hace falta guardar de quién es el
# turno: las fichas se alternan, así que el tablero ya lo determina.
Memoria = dict[tuple[str, ...], int]


def mejor_jugada(tablero: Tablero, ficha: str) -> Casilla:
    """Devuelve la mejor casilla para `ficha`, a la que le toca jugar."""
    if tablero.terminado():
        raise ValueError("la partida ya terminó")

    # Vive solo durante esta llamada porque los puntajes dependen de `ficha`.
    memoria: Memoria = {}
    puntajes: dict[Casilla, int] = {}
    for casilla in tablero.casillas_libres():
        tablero.jugar(*casilla, ficha)
        puntajes[casilla] = _minimax(tablero, rival(ficha), ficha, memoria)
        tablero.deshacer(*casilla)
    return max(puntajes, key=puntajes.__getitem__)


def _minimax(tablero: Tablero, turno: str, ia: str, memoria: Memoria) -> int:
    """Puntúa la posición para `ia` si ambos juegan lo mejor posible.

    Positivo: gana la IA. Negativo: pierde. Cero: empate.
    """
    clave = tablero.estado()
    if clave not in memoria:
        memoria[clave] = _evaluar(tablero, turno, ia, memoria)
    return memoria[clave]


def _evaluar(tablero: Tablero, turno: str, ia: str, memoria: Memoria) -> int:
    """Calcula el puntaje de una posición que no está en la memoria."""
    libres = tablero.casillas_libres()

    # Casos base: sin ellos la recursión no terminaría.
    ganador = tablero.ganador()
    if ganador is not None:
        # Más casillas libres = final más temprano. Así la IA gana lo antes
        # posible y, si va a perder, lo demora. El +1 evita que una victoria
        # con el tablero lleno valga 0, igual que un empate.
        puntaje = len(libres) + 1
        return puntaje if ganador == ia else -puntaje
    if not libres:
        return 0

    puntajes: list[int] = []
    for casilla in libres:
        tablero.jugar(*casilla, turno)
        puntajes.append(_minimax(tablero, rival(turno), ia, memoria))
        tablero.deshacer(*casilla)
    # La IA busca el máximo; se supone que el rival elige lo peor para ella.
    return max(puntajes) if turno == ia else min(puntajes)
