"""Guardado de las sesiones de trabajo completadas."""

import csv
from datetime import datetime
from pathlib import Path

ENCABEZADO = ("inicio", "fin", "minutos")


def guardar_sesion(ruta: Path, inicio: datetime, fin: datetime, minutos: int) -> None:
    """Agrega una sesión al final del CSV y lo crea si no existe."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    # Se agrega en vez de reescribir: un corte no pone en riesgo lo ya guardado.
    with ruta.open("a", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        if archivo.tell() == 0:
            escritor.writerow(ENCABEZADO)
        escritor.writerow(
            (
                inicio.isoformat(sep=" ", timespec="seconds"),
                fin.isoformat(sep=" ", timespec="seconds"),
                minutos,
            )
        )
