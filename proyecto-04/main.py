"""Piedra, papel o tijera contra la computadora, en consola."""

import random

from reglas import (
    COMPUTADORA,
    EMPATE,
    JUGADOR,
    VENCE_A,
    decidir_ganador,
    normalizar_jugada,
    victorias_necesarias,
)


def pedir_meta() -> int:
    """Pide al mejor de cuántas rondas jugar y devuelve las victorias necesarias."""
    while True:
        texto = input("¿Al mejor de cuántas rondas? (1, 3, 5...): ").strip()
        try:
            rondas = int(texto)
        except ValueError:
            print(f"'{texto}' no es un número entero. Probá de nuevo.")
            continue
        try:
            return victorias_necesarias(rondas)
        except ValueError as error:
            print(error)


def pedir_jugada() -> str:
    """Pide una jugada hasta que sea válida."""
    while True:
        try:
            return normalizar_jugada(input(f"Tu jugada ({', '.join(VENCE_A)}): "))
        except ValueError as error:
            print(error)


def jugar_ronda() -> str:
    """Juega una ronda, muestra el resultado y devuelve quién ganó."""
    jugador = pedir_jugada()
    # choice necesita una secuencia con índices, y un diccionario no lo es.
    computadora = random.choice(list(VENCE_A))
    print(f"La computadora eligió {computadora}.")

    ganador = decidir_ganador(jugador, computadora)
    if ganador == EMPATE:
        print("Empate: la ronda se repite.")
    elif ganador == JUGADOR:
        print(f"Ganaste la ronda: {jugador} vence a {computadora}.")
    else:
        print(f"Perdiste la ronda: {computadora} vence a {jugador}.")
    return ganador


def jugar_partida(meta: int) -> str:
    """Juega rondas hasta que alguien llegue a la meta y devuelve quién ganó."""
    marcador = {JUGADOR: 0, COMPUTADORA: 0}
    print(f"\nGana quien llegue primero a {meta}.")
    while True:
        print()
        ganador = jugar_ronda()
        # Los empates no suman, así la partida siempre termina con un ganador.
        if ganador != EMPATE:
            marcador[ganador] += 1
        print(f"Marcador: vos {marcador[JUGADOR]} - {marcador[COMPUTADORA]} computadora")
        if ganador != EMPATE and marcador[ganador] == meta:
            return ganador


def quiere_revancha() -> bool:
    """Pregunta si se juega otra partida."""
    while True:
        respuesta = input("\n¿Revancha? (s/n): ").strip().lower()
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("Respondé s o n.")


def main() -> None:
    """Juega partidas hasta que el usuario no quiera revancha."""
    print("=== Piedra, papel o tijera ===")
    try:
        meta = pedir_meta()
        while True:
            if jugar_partida(meta) == JUGADOR:
                print("\n¡Ganaste la partida!")
            else:
                print("\nLa computadora ganó la partida.")
            if not quiere_revancha():
                break
        print("¡Hasta luego!")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        print("\n¡Hasta luego!")


if __name__ == "__main__":
    main()
