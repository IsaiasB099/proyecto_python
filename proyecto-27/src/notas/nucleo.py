"""Núcleo del paquete: conexión a SQLite y operaciones sobre las notas.

No imprime ni lee argumentos, así se puede usar desde otro programa.

Los valores viajan siempre como parámetros (?), nunca pegados al SQL: así
SQLite los trata como datos y no puede ejecutarlos.
"""

import sqlite3
from collections.abc import Iterable
from dataclasses import dataclass, field
from importlib.resources import files
from pathlib import Path


class NotaNoEncontrada(LookupError):
    """No existe una nota con el id pedido."""

    def __init__(self, nota_id: int) -> None:
        super().__init__(f"no existe la nota {nota_id}")


@dataclass
class Nota:
    """Una nota con sus etiquetas."""

    id: int
    texto: str
    creada_en: str
    etiquetas: list[str] = field(default_factory=list)


def crear_esquema(conexion: sqlite3.Connection) -> None:
    """Crea las tablas que falten, sin tocar las que ya existen."""
    # importlib.resources encuentra el archivo dentro del paquete instalado, sin
    # depender de la carpeta actual ni de dónde lo haya puesto pip.
    esquema = files("notas").joinpath("schema.sql").read_text(encoding="utf-8")
    conexion.executescript(esquema)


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


def _normalizar_etiqueta(nombre: str) -> str:
    """Unifica la escritura para que "Casa" y "casa " sean la misma etiqueta."""
    nombre = nombre.strip().lower()
    if not nombre:
        raise ValueError("la etiqueta no puede estar vacía")
    return nombre


def _escapar_like(texto: str) -> str:
    """Hace que % y _ se busquen como caracteres comunes, no como comodines."""
    # La barra va primero para no escapar las que agregan los otros reemplazos.
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _insertar_etiquetas(
    conexion: sqlite3.Connection, nota_id: int, nombres: Iterable[str]
) -> None:
    """Inserta etiquetas ya normalizadas, sin confirmar la transacción."""
    # DO NOTHING: repetir una etiqueta no es un error.
    conexion.executemany(
        "INSERT INTO etiquetas (nota_id, nombre) VALUES (?, ?) "
        "ON CONFLICT (nota_id, nombre) DO NOTHING",
        [(nota_id, nombre) for nombre in nombres],
    )


def agregar(
    conexion: sqlite3.Connection, texto: str, etiquetas: Iterable[str] = ()
) -> int:
    """Guarda una nota con sus etiquetas y devuelve su id."""
    texto = texto.strip()
    if not texto:
        raise ValueError("la nota no puede estar vacía")
    nombres = [_normalizar_etiqueta(nombre) for nombre in etiquetas]
    # Una sola transacción: si algo falla, no queda una nota a medio guardar.
    with conexion:
        cursor = conexion.execute("INSERT INTO notas (texto) VALUES (?)", (texto,))
        nota_id = cursor.lastrowid
        # El tipo es int | None, pero tras un INSERT siempre hay id. El assert
        # se lo aclara a mypy.
        assert nota_id is not None
        _insertar_etiquetas(conexion, nota_id, nombres)
    return nota_id


def etiquetar(
    conexion: sqlite3.Connection, nota_id: int, etiquetas: Iterable[str]
) -> None:
    """Agrega etiquetas a una nota existente."""
    nombres = [_normalizar_etiqueta(nombre) for nombre in etiquetas]
    existe = conexion.execute("SELECT 1 FROM notas WHERE id = ?", (nota_id,))
    if existe.fetchone() is None:
        raise NotaNoEncontrada(nota_id)
    with conexion:
        _insertar_etiquetas(conexion, nota_id, nombres)


def eliminar(conexion: sqlite3.Connection, nota_id: int) -> None:
    """Borra una nota. Sus etiquetas se borran solas por ON DELETE CASCADE."""
    with conexion:
        cursor = conexion.execute("DELETE FROM notas WHERE id = ?", (nota_id,))
    if cursor.rowcount == 0:
        raise NotaNoEncontrada(nota_id)


def listar(conexion: sqlite3.Connection) -> list[Nota]:
    """Devuelve todas las notas, de la más vieja a la más nueva."""
    return buscar(conexion)


def buscar(
    conexion: sqlite3.Connection,
    texto: str | None = None,
    etiqueta: str | None = None,
) -> list[Nota]:
    """Devuelve las notas que cumplen todos los filtros indicados."""
    condiciones: list[str] = []
    parametros: list[str] = []
    if texto is not None:
        condiciones.append(r"n.texto LIKE ? ESCAPE '\'")
        parametros.append(f"%{_escapar_like(texto)}%")
    if etiqueta is not None:
        # Subconsulta y no un filtro sobre el JOIN: ese filtro ocultaría las
        # demás etiquetas de las notas encontradas.
        condiciones.append("n.id IN (SELECT nota_id FROM etiquetas WHERE nombre = ?)")
        parametros.append(_normalizar_etiqueta(etiqueta))

    # Solo se concatenan fragmentos fijos de este archivo, nunca valores.
    filtro = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""
    # LEFT JOIN para incluir también las notas sin etiquetas.
    filas = conexion.execute(
        f"""
        SELECT n.id, n.texto, datetime(n.creada_en, 'localtime') AS creada_en,
               e.nombre AS etiqueta
        FROM notas AS n
        LEFT JOIN etiquetas AS e ON e.nota_id = n.id
        {filtro}
        ORDER BY n.id, e.nombre
        """,
        parametros,
    )
    return _agrupar(filas)


def _agrupar(filas: Iterable[sqlite3.Row]) -> list[Nota]:
    """Junta las filas del JOIN (una por etiqueta) en una Nota por id."""
    notas: dict[int, Nota] = {}
    for fila in filas:
        nota = notas.get(fila["id"])
        if nota is None:
            nota = Nota(fila["id"], fila["texto"], fila["creada_en"])
            notas[nota.id] = nota
        if fila["etiqueta"] is not None:
            nota.etiquetas.append(fila["etiqueta"])
    return list(notas.values())
