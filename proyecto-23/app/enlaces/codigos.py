"""Generación de códigos cortos en base62."""

import secrets
import string

ALFABETO = string.digits + string.ascii_letters
LARGO = 6  # 62**6 son unos 56.800 millones de combinaciones.


def generar_codigo(largo: int = LARGO) -> str:
    """Devuelve un código base62 al azar.

    Usa `secrets` y no `random` porque los códigos de `random` se pueden
    predecir después de ver unos cuantos.
    """
    return "".join(secrets.choice(ALFABETO) for _ in range(largo))
