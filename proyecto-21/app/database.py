"""Conexión a SQLite y sesión por petición."""

from collections.abc import Iterator
from pathlib import Path
from sqlite3 import Connection

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Ruta absoluta: la base es la misma sin importar desde dónde se arranque.
RUTA_BD = Path(__file__).resolve().parent.parent / "tareas.db"


class Base(DeclarativeBase):
    """Clase madre de todas las tablas."""


def activar_claves_foraneas(motor: Engine) -> None:
    """Hace que SQLite respete las claves foráneas en cada conexión."""

    # SQLite las ignora por defecto, y sin ellas se podría borrar un usuario
    # dejando tareas que apuntan a alguien que ya no existe.
    @event.listens_for(motor, "connect")
    def _al_conectar(conexion: Connection, _registro: object) -> None:
        conexion.execute("PRAGMA foreign_keys=ON")


# FastAPI atiende cada petición en un pool de hilos, y una misma sesión puede
# pasar de un hilo a otro; por eso se desactiva el control de SQLite.
engine = create_engine(
    f"sqlite:///{RUTA_BD}", connect_args={"check_same_thread": False}
)
activar_claves_foraneas(engine)
SesionLocal = sessionmaker(bind=engine)


def obtener_sesion() -> Iterator[Session]:
    """Dependencia que abre una sesión por petición y la cierra siempre."""
    with SesionLocal() as sesion:
        yield sesion
