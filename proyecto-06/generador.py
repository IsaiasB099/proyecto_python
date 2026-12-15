"""Generación de contraseñas seguras. No usa input ni print."""

import secrets
import string

LONGITUD_MINIMA = 8
LONGITUD_MAXIMA = 64
CANTIDAD_MAXIMA = 100


def validar_longitud(longitud: int) -> None:
    """Lanza ValueError si la longitud está fuera del rango permitido."""
    if not LONGITUD_MINIMA <= longitud <= LONGITUD_MAXIMA:
        raise ValueError(
            f"La longitud debe estar entre {LONGITUD_MINIMA} y {LONGITUD_MAXIMA}."
        )


def validar_cantidad(cantidad: int) -> None:
    """Lanza ValueError si la cantidad está fuera del rango permitido."""
    if not 1 <= cantidad <= CANTIDAD_MAXIMA:
        raise ValueError(f"La cantidad debe estar entre 1 y {CANTIDAD_MAXIMA}.")


def generar(
    longitud: int = 16,
    mayusculas: bool = True,
    minusculas: bool = True,
    numeros: bool = True,
    simbolos: bool = True,
) -> str:
    """Genera una contraseña con al menos un carácter de cada tipo activado.

    Lanza ValueError si la longitud no es válida o no hay ningún tipo activado.
    """
    validar_longitud(longitud)
    # Se usa ascii_* y no letras con tilde o ñ porque muchos sitios las rechazan.
    opciones = [
        (mayusculas, string.ascii_uppercase),
        (minusculas, string.ascii_lowercase),
        (numeros, string.digits),
        (simbolos, string.punctuation),
    ]
    tipos = [caracteres for activado, caracteres in opciones if activado]
    if not tipos:
        raise ValueError("Hay que activar al menos un tipo de carácter.")

    # Se usa secrets y no random porque random es predecible: quien vea
    # suficientes resultados puede calcular los siguientes.
    elegidos = [secrets.choice(tipo) for tipo in tipos]
    todos = "".join(tipos)
    elegidos += [secrets.choice(todos) for _ in range(longitud - len(elegidos))]

    # Sin mezclar, los primeros caracteres seguirían siempre el mismo orden de
    # tipos, y eso le daría pistas a un atacante.
    secrets.SystemRandom().shuffle(elegidos)
    return "".join(elegidos)


def generar_varias(
    cantidad: int,
    longitud: int = 16,
    mayusculas: bool = True,
    minusculas: bool = True,
    numeros: bool = True,
    simbolos: bool = True,
) -> list[str]:
    """Genera varias contraseñas con las mismas opciones.

    Lanza ValueError si la cantidad o alguna opción no es válida.
    """
    validar_cantidad(cantidad)
    return [
        generar(longitud, mayusculas, minusculas, numeros, simbolos)
        for _ in range(cantidad)
    ]
