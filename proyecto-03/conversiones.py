"""Tablas de unidades y funciones de conversión. No usa input ni print."""

import math
from typing import NamedTuple


class Unidad(NamedTuple):
    """Cómo llevar una unidad a la unidad base de su categoría."""

    factor: float
    # Cuánto marca esta unidad cuando la base vale 0. Solo lo necesitan las
    # temperaturas: 0 °C son 32 °F, pero 0 metros son 0 pies.
    cero: float = 0.0


# Cada unidad se define solo respecto de la base (la de factor 1), así agregar
# una unidad es agregar una línea y no una fórmula por cada par posible.
CATEGORIAS: dict[str, dict[str, Unidad]] = {
    "temperatura": {
        "C": Unidad(1),
        "F": Unidad(5 / 9, cero=32),
        "K": Unidad(1, cero=273.15),
    },
    "longitud": {
        "mm": Unidad(0.001),
        "cm": Unidad(0.01),
        "m": Unidad(1),
        "km": Unidad(1000),
        "in": Unidad(0.0254),
        "ft": Unidad(0.3048),
        "mi": Unidad(1609.344),
    },
    "peso": {
        "mg": Unidad(0.000001),
        "g": Unidad(0.001),
        "kg": Unidad(1),
        "t": Unidad(1000),
        "oz": Unidad(0.028349523125),
        "lb": Unidad(0.45359237),
    },
}

# Menor valor con sentido físico, en la unidad base (cero absoluto en °C).
MINIMOS: dict[str, float] = {"temperatura": -273.15, "longitud": 0, "peso": 0}

# Los float no son exactos: sin este margen, -459.67 °F (el cero absoluto)
# podría rechazarse por una diferencia en el último decimal.
TOLERANCIA = 1e-9


def buscar_unidad(categoria: str, texto: str) -> str:
    """Devuelve el nombre de la unidad tal como está en la tabla.

    Ignora mayúsculas y espacios. Lanza ValueError si no existe.
    """
    if categoria not in CATEGORIAS:
        raise ValueError(f"La categoría '{categoria}' no existe.")
    buscada = texto.strip().lower()
    for nombre in CATEGORIAS[categoria]:
        if nombre.lower() == buscada:
            return nombre
    validas = ", ".join(CATEGORIAS[categoria])
    raise ValueError(f"La unidad '{texto}' no existe. Opciones: {validas}.")


def convertir(categoria: str, origen: str, destino: str, valor: float) -> float:
    """Convierte valor de una unidad a otra, pasando por la unidad base.

    Lanza ValueError si la categoría, una unidad o el valor no son válidos.
    """
    # buscar_unidad va primero porque también valida que la categoría exista.
    origen = buscar_unidad(categoria, origen)
    destino = buscar_unidad(categoria, destino)
    desde = CATEGORIAS[categoria][origen]
    hasta = CATEGORIAS[categoria][destino]

    base = (valor - desde.cero) * desde.factor
    if base < MINIMOS[categoria] - TOLERANCIA:
        raise ValueError(f"{valor:g} {origen} es menos que el mínimo posible.")

    resultado = base / hasta.factor + hasta.cero
    # float() acepta textos como "nan" o "1e999", que no son valores útiles.
    if not math.isfinite(resultado):
        raise ValueError("El valor no es un número que se pueda convertir.")
    return resultado
