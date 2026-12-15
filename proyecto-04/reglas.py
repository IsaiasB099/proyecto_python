"""Reglas de piedra, papel o tijera. No usa input ni print."""

# A qué jugadas les gana cada una. Los valores son tuplas, aunque hoy tengan un
# solo elemento, para poder sumar jugadas (lagarto, Spock) sin tocar funciones.
VENCE_A: dict[str, tuple[str, ...]] = {
    "piedra": ("tijera",),
    "papel": ("piedra",),
    "tijera": ("papel",),
}

JUGADOR = "jugador"
COMPUTADORA = "computadora"
EMPATE = "empate"


def normalizar_jugada(texto: str) -> str:
    """Devuelve la jugada tal como está en la tabla.

    Ignora mayúsculas y espacios. Lanza ValueError si no existe.
    """
    jugada = texto.strip().lower()
    if jugada not in VENCE_A:
        raise ValueError(
            f"'{texto}' no es una jugada válida. Opciones: {', '.join(VENCE_A)}."
        )
    return jugada


def decidir_ganador(jugador: str, computadora: str) -> str:
    """Devuelve JUGADOR, COMPUTADORA o EMPATE según las dos jugadas."""
    if jugador == computadora:
        return EMPATE
    # Una sola consulta al diccionario reemplaza un if por cada combinación.
    if computadora in VENCE_A[jugador]:
        return JUGADOR
    return COMPUTADORA


def victorias_necesarias(rondas: int) -> int:
    """Devuelve cuántas victorias son mayoría al mejor de `rondas`.

    Lanza ValueError si rondas no es un número impar positivo.
    """
    # Con una cantidad par podrían terminar igualados y no habría ganador.
    if rondas < 1 or rondas % 2 == 0:
        raise ValueError("La cantidad de rondas debe ser impar y mayor que 0.")
    return rondas // 2 + 1
