"""Tablas de la base de datos."""

from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import Column, Enum, ForeignKey, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Estado(StrEnum):
    """Estados posibles de una tarea."""

    PENDIENTE = "pendiente"
    EN_PROGRESO = "en_progreso"
    HECHA = "hecha"


def _ahora_utc() -> datetime:
    # SQLite no guarda la zona horaria: se guarda siempre en UTC y el esquema
    # de salida se encarga de indicarlo.
    return datetime.now(UTC).replace(tzinfo=None)


# Tabla intermedia: una tarea tiene varias etiquetas y cada etiqueta puede
# estar en varias tareas.
tarea_etiqueta = Table(
    "tarea_etiqueta",
    Base.metadata,
    Column(
        "tarea_id", ForeignKey("tareas.id", ondelete="CASCADE"), primary_key=True
    ),
    Column(
        "etiqueta_id",
        ForeignKey("etiquetas.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Usuario(Base):
    """Persona dueña de tareas."""

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254), unique=True)


class Etiqueta(Base):
    """Palabra para clasificar tareas."""

    __tablename__ = "etiquetas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(30), unique=True)


class Tarea(Base):
    """Tarea de un usuario."""

    __tablename__ = "tareas"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(200))
    descripcion: Mapped[str] = mapped_column(String(2000))
    # values_callable guarda "en_progreso" en vez del nombre "EN_PROGRESO".
    estado: Mapped[Estado] = mapped_column(
        Enum(Estado, values_callable=lambda e: [x.value for x in e])
    )
    prioridad: Mapped[int]
    creada_en: Mapped[datetime] = mapped_column(default=_ahora_utc)
    # RESTRICT: la base misma impide borrar un usuario que tiene tareas.
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="RESTRICT"), index=True
    )

    etiquetas: Mapped[list[Etiqueta]] = relationship(
        secondary=tarea_etiqueta, order_by=Etiqueta.nombre
    )
