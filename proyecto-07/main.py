"""Juego del ahorcado en consola."""

import random
from pathlib import Path

from dibujo import ETAPAS

# Se arma a partir de la ubicación de este archivo para que el juego funcione
# desde cualquier carpeta.
RUTA_PALABRAS = Path(__file__).parent / "palabras.txt"

# Sale de los dibujos para que el límite y las etapas coincidan siempre.
MAX_ERRORES = len(ETAPAS) - 1

# Se listan a mano porque str.isalpha() también acepta letras con tilde, que no
# aparecen en las palabras y harían perder un intento.
LETRAS_VALIDAS = set("abcdefghijklmnñopqrstuvwxyz")


def cargar_palabras(ruta: Path) -> list[str]:
    """Lee las palabras del archivo, una por línea.

    Lanza FileNotFoundError si no existe y ValueError si su contenido no sirve.
    """
    with open(ruta, encoding="utf-8") as archivo:
        palabras = [linea.strip().lower() for linea in archivo if linea.strip()]
    if not palabras:
        raise ValueError(f"{ruta.name} no tiene palabras.")
    for palabra in palabras:
        # Una palabra con tilde o espacios sería imposible de adivinar.
        if not set(palabra) <= LETRAS_VALIDAS:
            raise ValueError(
                f"'{palabra}' no sirve: {ruta.name} solo admite letras sin tilde."
            )
    return palabras


def ocultar(palabra: str, usadas: set[str]) -> str:
    """Devuelve la palabra con guiones en las letras sin adivinar."""
    return " ".join(letra if letra in usadas else "_" for letra in palabra)


def validar_letra(texto: str) -> str:
    """Devuelve la letra en minúscula. Lanza ValueError si no es válida."""
    letra = texto.strip().lower()
    # Se revisa el largo aparte para dar un mensaje más útil.
    if len(letra) != 1:
        raise ValueError("Escribí una sola letra.")
    if letra not in LETRAS_VALIDAS:
        raise ValueError(f"'{letra}' no sirve: usá letras de la a a la z, sin tilde.")
    return letra


def mostrar_estado(palabra: str, usadas: set[str], errores: int) -> None:
    """Muestra el dibujo, la palabra y las letras usadas."""
    print(ETAPAS[errores])
    print(f"\nPalabra: {ocultar(palabra, usadas)}")
    print(f"Letras usadas: {' '.join(sorted(usadas)) or '-'}")
    print(f"Errores: {errores}/{MAX_ERRORES}")


def jugar(palabra: str) -> bool:
    """Juega una partida. Devuelve True si se adivina la palabra."""
    usadas: set[str] = set()
    errores = 0
    while errores < MAX_ERRORES:
        mostrar_estado(palabra, usadas, errores)
        try:
            letra = validar_letra(input("Letra: "))
        except ValueError as error:
            print(f"Error: {error}")
            continue
        if letra in usadas:
            print(f"Ya usaste la '{letra}'. No suma error.")
            continue
        usadas.add(letra)
        if letra in palabra:
            print(f"¡Bien! La '{letra}' está.")
        else:
            errores += 1
            print(f"La '{letra}' no está.")
        # Se ganó cuando todas las letras de la palabra están entre las usadas.
        if set(palabra) <= usadas:
            print(f"\n¡Ganaste! La palabra era '{palabra}'.")
            return True
    print(ETAPAS[errores])
    print(f"\nPerdiste. La palabra era '{palabra}'.")
    return False


def main() -> None:
    """Carga las palabras y juega partidas hasta que el usuario quiera salir."""
    try:
        palabras = cargar_palabras(RUTA_PALABRAS)
    except FileNotFoundError:
        print(f"Error: no se encontró el archivo {RUTA_PALABRAS}.")
        return
    except ValueError as error:
        print(f"Error: {error}")
        return

    print("=== Ahorcado ===")
    try:
        while True:
            jugar(random.choice(palabras))
            respuesta = input("\n¿Otra partida? [s/N]: ").strip().lower()
            if respuesta not in ("s", "si", "sí"):
                break
        print("¡Hasta luego!")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        print("\n¡Hasta luego!")


if __name__ == "__main__":
    main()
