"""Conexión a la base de datos y creación del esquema."""

import sqlite3
from pathlib import Path

RUTA_ESQUEMA = Path(__file__).resolve().parent.parent / "schema.sql"


def crear_esquema(conexion: sqlite3.Connection) -> None:
    """Crea las tablas que falten, sin tocar las que ya existen."""
    conexion.executescript(RUTA_ESQUEMA.read_text(encoding="utf-8"))


def conectar(ruta: str | Path) -> sqlite3.Connection:
    """Abre la base (la crea si no existe) y la deja lista para usar.

    Quien llama es responsable de cerrar la conexión.
    """
    conexion = sqlite3.connect(ruta)
    try:
        # Permite leer las columnas por nombre: fila["texto"].
        conexion.row_factory = sqlite3.Row
        # SQLite ignora las claves foráneas salvo que se activen en cada
        # conexión. Sin esto, ON DELETE CASCADE no haría nada.
        conexion.execute("PRAGMA foreign_keys = ON")
        crear_esquema(conexion)
    except Exception:
        conexion.close()
        raise
    return conexion
