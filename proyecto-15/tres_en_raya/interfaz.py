"""Interfaz de consola: el único módulo que usa input y print."""

from tres_en_raya.ia import mejor_jugada
from tres_en_raya.tablero import (
    TAMANO,
    VACIA,
    Casilla,
    JugadaInvalida,
    Tablero,
    rival,
)


def _numero(fila: int, columna: int) -> int:
    """Convierte una casilla en el número del 1 al 9 que ve el jugador."""
    return fila * TAMANO + columna + 1


def _dibujar(tablero: Tablero) -> str:
    """Arma el tablero como texto, con las casillas libres numeradas."""
    filas = []
    for f in range(TAMANO):
        celdas = []
        for c in range(TAMANO):
            valor = tablero.ver(f, c)
            celdas.append(str(_numero(f, c)) if valor == VACIA else valor)
        filas.append(" " + " | ".join(celdas))
    return "\n---+---+---\n".join(filas)


def _preguntar_si_empieza() -> bool:
    """Pregunta si empieza el jugador, hasta recibir una respuesta válida."""
    while True:
        respuesta = input("¿Querés empezar vos? (s/n): ").strip().lower()
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("Respondé s o n.")


def _pedir_casilla() -> Casilla:
    """Pide un número y lo convierte en fila y columna."""
    while True:
        try:
            numero = int(input("Tu jugada (1-9): "))
        except ValueError:
            print("Escribí un número del 1 al 9.")
            continue
        # El rango lo valida el tablero, que es quien conoce las reglas.
        return divmod(numero - 1, TAMANO)


def _turno_jugador(tablero: Tablero, ficha: str) -> None:
    """Repite el pedido hasta que el tablero acepte la jugada."""
    while True:
        try:
            tablero.jugar(*_pedir_casilla(), ficha)
            return
        except JugadaInvalida as error:
            print(f"Jugada inválida: {error}.")


def _turno_ia(tablero: Tablero, ficha: str) -> None:
    """Juega la IA y avisa qué casilla eligió."""
    casilla = mejor_jugada(tablero, ficha)
    tablero.jugar(*casilla, ficha)
    print(f"La IA juega en {_numero(*casilla)}.")


def _jugar_partida() -> None:
    """Juega una partida completa y anuncia el resultado."""
    print("=== Tres en raya ===")
    # X siempre empieza, como en el juego clásico.
    jugador = "X" if _preguntar_si_empieza() else "O"
    print(f"Jugás con {jugador}.")

    tablero = Tablero()
    turno = "X"
    print(f"\n{_dibujar(tablero)}\n")
    while not tablero.terminado():
        if turno == jugador:
            _turno_jugador(tablero, turno)
        else:
            _turno_ia(tablero, turno)
        print(f"\n{_dibujar(tablero)}\n")
        turno = rival(turno)

    ganador = tablero.ganador()
    if ganador is None:
        print("Empate.")
    elif ganador == jugador:
        print("¡Ganaste!")
    else:
        print("Ganó la IA.")


def main() -> int:
    """Corre el juego y devuelve el código de salida."""
    try:
        _jugar_partida()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C y Ctrl+D son formas normales de salir, no errores.
        print("\nPartida cancelada.")
    return 0
