"""El movimiento (gasto o ingreso) y sus reglas de validación."""

import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

MONTO_MAXIMO = Decimal("999999999999.99")


class MovimientoInvalidoError(ValueError):
    """Algún dato del movimiento no es válido."""


class Tipo(StrEnum):
    """Define si el movimiento suma o resta en el balance."""

    GASTO = "gasto"
    INGRESO = "ingreso"


def normalizar_categoria(texto: str) -> str:
    """Unifica mayúsculas y espacios para que "Comida" y "comida " coincidan."""
    return " ".join(texto.split()).lower()


def parsear_monto(texto: str) -> Decimal:
    """Convierte un texto como "1500" o "1500,50" en un monto."""
    texto = texto.strip()
    # Decimal() solo no alcanza: también acepta "NaN", "Infinity" o "1e5".
    # "1.500" se rechaza porque no se sabe si es mil quinientos o uno y medio.
    if not re.fullmatch(r"-?[0-9]+([.,][0-9]{1,2})?", texto):
        raise MovimientoInvalidoError(
            "el monto tiene que ser un número sin separador de miles y con "
            "hasta 2 decimales (ej. 1500 o 1500,50)."
        )
    monto = Decimal(texto.replace(",", "."))
    validar_monto(monto)
    return monto


def validar_monto(monto: Decimal) -> None:
    """Lanza un error si el monto no es positivo o se pasa de los límites."""
    if not monto.is_finite() or monto <= 0:
        raise MovimientoInvalidoError("el monto tiene que ser mayor que 0.")
    if monto > MONTO_MAXIMO:
        raise MovimientoInvalidoError("el monto es demasiado grande.")
    if monto != round(monto, 2):
        raise MovimientoInvalidoError("el monto admite hasta 2 decimales.")


def parsear_fecha(texto: str) -> date:
    """Convierte un texto AAAA-MM-DD en una fecha."""
    try:
        return datetime.strptime(texto.strip(), "%Y-%m-%d").date()
    except ValueError:
        raise MovimientoInvalidoError(
            "la fecha no existe o no tiene el formato AAAA-MM-DD."
        ) from None


def formatear_monto(monto: Decimal) -> str:
    """Escribe el monto con punto para los miles y coma para los decimales."""
    # Python usa los signos al revés (1,234.56): se intercambian de una vez.
    return f"{monto:,.2f}".translate(str.maketrans(",.", ".,"))


# Inmutable: si se pudiera modificar, quedaría inválido después de validarlo.
@dataclass(frozen=True)
class Movimiento:
    """Un gasto o ingreso. No se puede crear con datos inválidos."""

    tipo: Tipo
    monto: Decimal
    categoria: str
    fecha: date
    descripcion: str = ""

    def __post_init__(self) -> None:
        """Valida el monto y normaliza los textos."""
        validar_monto(self.monto)
        categoria = normalizar_categoria(self.categoria)
        if not categoria:
            raise MovimientoInvalidoError("la categoría no puede estar vacía.")
        # frozen=True bloquea la asignación común; esta es la forma prevista
        # de ajustar un campo durante la creación.
        object.__setattr__(self, "categoria", categoria)
        object.__setattr__(self, "descripcion", " ".join(self.descripcion.split()))

    def __str__(self) -> str:
        """Devuelve el movimiento en una línea, para los listados."""
        signo = "-" if self.tipo is Tipo.GASTO else "+"
        monto = signo + formatear_monto(self.monto)
        linea = f"{self.fecha}  {monto:>16}  {self.categoria:<15}  {self.descripcion}"
        return linea.rstrip()
