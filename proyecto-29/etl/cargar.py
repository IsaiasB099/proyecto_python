"""Carga idempotente en SQLite."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from etl.transformar import Autor, Cita

ESQUEMA = """
CREATE TABLE IF NOT EXISTS autores (
    slug TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    nacimiento TEXT,
    lugar TEXT,
    descripcion TEXT
);
CREATE TABLE IF NOT EXISTS citas (
    id INTEGER PRIMARY KEY,
    texto TEXT NOT NULL,
    autor_slug TEXT NOT NULL REFERENCES autores(slug),
    UNIQUE (texto, autor_slug)
);
CREATE TABLE IF NOT EXISTS etiquetas (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS cita_etiqueta (
    cita_id INTEGER NOT NULL REFERENCES citas(id),
    etiqueta_id INTEGER NOT NULL REFERENCES etiquetas(id),
    PRIMARY KEY (cita_id, etiqueta_id)
);
"""

# Lo que produce una petición: las citas de una página o la ficha de un autor.
Elemento = list[Cita] | Autor


@contextmanager
def abrir(ruta: Path) -> Iterator[sqlite3.Connection]:
    """Abre la base, crea el esquema si falta y la cierra al salir."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    # check_same_thread=False permite abrir en un hilo y escribir en otro. Es
    # seguro porque en cada versión escribe un solo consumidor.
    conexion = sqlite3.connect(ruta, check_same_thread=False)
    try:
        conexion.execute("PRAGMA foreign_keys = ON")
        conexion.executescript(ESQUEMA)
        yield conexion
    finally:
        conexion.close()


def guardar(conexion: sqlite3.Connection, elemento: Elemento) -> None:
    """Guarda un elemento completo o nada."""
    # La conexión como contexto confirma al salir y revierte si hay error.
    with conexion:
        if isinstance(elemento, Autor):
            _guardar_autor(conexion, elemento)
        else:
            for cita in elemento:
                _guardar_cita(conexion, cita)


def _guardar_autor(conexion: sqlite3.Connection, autor: Autor) -> None:
    conexion.execute(
        """
        INSERT INTO autores (slug, nombre, nacimiento, lugar, descripcion)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT (slug) DO UPDATE SET
            nombre = excluded.nombre,
            nacimiento = excluded.nacimiento,
            lugar = excluded.lugar,
            descripcion = excluded.descripcion
        """,
        (autor.slug, autor.nombre, autor.nacimiento, autor.lugar, autor.descripcion),
    )


def _guardar_cita(conexion: sqlite3.Connection, cita: Cita) -> None:
    # La ficha puede llegar después de la cita, o no llegar nunca si falla: se
    # crea el autor con solo el nombre. DO NOTHING hace que la ficha siempre
    # gane, sin importar el orden, que con concurrencia es impredecible.
    conexion.execute(
        "INSERT INTO autores (slug, nombre) VALUES (?, ?) ON CONFLICT DO NOTHING",
        (cita.autor_slug, cita.autor),
    )
    clave = (cita.texto, cita.autor_slug)
    conexion.execute(
        "INSERT INTO citas (texto, autor_slug) VALUES (?, ?) ON CONFLICT DO NOTHING",
        clave,
    )
    (cita_id,) = conexion.execute(
        "SELECT id FROM citas WHERE texto = ? AND autor_slug = ?", clave
    ).fetchone()

    # Borrar y volver a vincular refleja también las etiquetas quitadas.
    conexion.execute("DELETE FROM cita_etiqueta WHERE cita_id = ?", (cita_id,))
    for etiqueta in cita.etiquetas:
        conexion.execute(
            "INSERT INTO etiquetas (nombre) VALUES (?) ON CONFLICT DO NOTHING",
            (etiqueta,),
        )
        conexion.execute(
            """
            INSERT INTO cita_etiqueta (cita_id, etiqueta_id)
            SELECT ?, id FROM etiquetas WHERE nombre = ?
            """,
            (cita_id, etiqueta),
        )
