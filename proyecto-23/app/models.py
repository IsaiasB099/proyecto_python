"""Tablas de la base de datos."""

from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash


class Base(DeclarativeBase):
    """Clase base de los modelos."""


db = SQLAlchemy(model_class=Base)


class Usuario(db.Model):
    """Cuenta que puede crear enlaces."""

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(30), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))

    enlaces: Mapped[list["Enlace"]] = relationship(back_populates="usuario")

    def fijar_password(self, password: str) -> None:
        """Guarda el hash; la contraseña original no se almacena nunca."""
        self.password_hash = generate_password_hash(password)

    def verificar_password(self, password: str) -> bool:
        """Indica si la contraseña corresponde al hash guardado."""
        return check_password_hash(self.password_hash, password)


class Enlace(db.Model):
    """Código corto que apunta a una URL."""

    __tablename__ = "enlaces"

    id: Mapped[int] = mapped_column(primary_key=True)
    # UNIQUE es la garantía real de que no haya códigos repetidos: un chequeo
    # previo en Python fallaría si dos peticiones llegan a la vez.
    codigo: Mapped[str] = mapped_column(String(10), unique=True)
    url: Mapped[str] = mapped_column(String(2048))
    visitas: Mapped[int] = mapped_column(default=0)
    creado: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)

    usuario: Mapped[Usuario] = relationship(back_populates="enlaces")
