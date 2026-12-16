"""Lectura y escritura de los movimientos en CSV."""

import csv
from collections.abc import Iterable
from pathlib import Path

from gastos.modelos import Movimiento, Tipo, parsear_fecha, parsear_monto

COLUMNAS = ["tipo", "monto", "categoria", "fecha", "descripcion"]


class ArchivoCorruptoError(Exception):
    """El CSV existe, pero su contenido no es válido."""


def _leer_fila(fila: list[str]) -> Movimiento:
    """Convierte una fila del CSV en un movimiento."""
    if len(fila) != len(COLUMNAS):
        raise ValueError(f"se esperaban {len(COLUMNAS)} columnas y hay {len(fila)}.")
    tipo, monto, categoria, fecha, descripcion = fila
    if tipo not in list(Tipo):
        raise ValueError(f"el tipo {tipo!r} no es 'gasto' ni 'ingreso'.")
    return Movimiento(
        Tipo(tipo), parsear_monto(monto), categoria, parsear_fecha(fecha), descripcion
    )


def cargar_movimientos(ruta: Path) -> list[Movimiento]:
    """Lee los movimientos. Si el archivo no existe, devuelve una lista vacía."""
    try:
        # utf-8-sig también lee la marca que Excel agrega al guardar.
        archivo = ruta.open(encoding="utf-8-sig", newline="")
    except FileNotFoundError:
        return []
    with archivo:
        lector = csv.reader(archivo, strict=True)
        try:
            if next(lector, None) != COLUMNAS:
                raise ValueError(f"el encabezado debe ser {','.join(COLUMNAS)}.")
            # Las líneas en blanco llegan como listas vacías y se ignoran.
            return [_leer_fila(fila) for fila in lector if fila]
        except UnicodeDecodeError:
            # Se lee por bloques, así que acá no se conoce la línea exacta.
            raise ArchivoCorruptoError("el archivo no está en UTF-8.") from None
        except (ValueError, csv.Error) as error:
            linea = max(lector.line_num, 1)
            raise ArchivoCorruptoError(f"línea {linea}: {error}") from error


def guardar_movimientos(ruta: Path, movimientos: Iterable[Movimiento]) -> None:
    """Guarda todos los movimientos, reemplazando el archivo anterior."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    # Se escribe aparte y después se reemplaza: si algo falla a mitad de la
    # escritura, el archivo original queda intacto.
    temporal = ruta.with_name(ruta.name + ".tmp")
    # newline="" deja que csv maneje los saltos de línea; sin eso, en Windows
    # aparecen líneas en blanco de más.
    with temporal.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(COLUMNAS)
        for m in movimientos:
            escritor.writerow(
                [m.tipo, f"{m.monto:.2f}", m.categoria, m.fecha, m.descripcion]
            )
    temporal.replace(ruta)
