"""Adivina el número: la computadora elige un número y el jugador lo adivina."""

import random

# Constantes en un solo lugar: cambiar la dificultad es tocar una línea.
MINIMO = 1
MAXIMO = 100
MAX_INTENTOS = 7


def elegir_secreto() -> int:
    """Devuelve un entero al azar entre MINIMO y MAXIMO, ambos incluidos."""
    # randint incluye los dos extremos (a diferencia de range).
    return random.randint(MINIMO, MAXIMO)


def comparar(intento: int, secreto: int) -> str:
    """Devuelve 'mayor' o 'menor' según dónde está el secreto, o 'correcto'.

    No usa input ni print: así la lógica del juego se prueba sin la consola.
    """
    if secreto > intento:
        return "mayor"
    if secreto < intento:
        return "menor"
    return "correcto"


def pedir_intento() -> int:
    """Pide un entero dentro del rango hasta que sea válido.

    Las entradas inválidas se resuelven acá adentro, por eso no llegan
    al contador de jugar() y no consumen intento.
    """
    while True:
        texto = input(f"Tu número ({MINIMO}-{MAXIMO}): ").strip()
        try:
            numero = int(texto)
        except ValueError:
            print(f"'{texto}' no es un número entero. Probá de nuevo.")
            continue
        if MINIMO <= numero <= MAXIMO:
            return numero
        print(f"El número tiene que estar entre {MINIMO} y {MAXIMO}.")


def jugar(secreto: int) -> None:
    """Juega una partida. Recibe el secreto para poder probarla con uno fijo."""
    intentos = 0
    while intentos < MAX_INTENTOS:
        intento = pedir_intento()
        intentos += 1
        resultado = comparar(intento, secreto)

        if resultado == "correcto":
            palabra = "intento" if intentos == 1 else "intentos"
            print(f"¡Adivinaste! El número era {secreto}. Usaste {intentos} {palabra}.")
            break

        restantes = MAX_INTENTOS - intentos
        print(f"El número secreto es {resultado}. Te quedan {restantes}.")
    else:
        # El else de un while solo corre si el bucle terminó sin break,
        # es decir, si se agotaron los intentos sin acertar.
        print(f"Se acabaron los intentos. El número era {secreto}.")


def main() -> None:
    """Prepara la partida y la ejecuta."""
    print(f"Pensé un número entre {MINIMO} y {MAXIMO}. Tenés {MAX_INTENTOS} intentos.")
    try:
        jugar(elegir_secreto())
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        print("\nJuego interrumpido. ¡Hasta luego!")


if __name__ == "__main__":
    main()
