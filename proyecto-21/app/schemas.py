"""Modelos de validación: qué acepta y qué devuelve la API."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Any, Generic, TypeVar

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)

from app.models import Estado, Etiqueta

T = TypeVar("T")

# Los enteros de SQLite son de 64 bits; un número mayor daría un error 500.
Id = Annotated[int, Field(ge=1, le=2**63 - 1)]
Nombre = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]
# Control básico de forma. EmailStr sería más estricto, pero pide otro paquete.
# En minúsculas para que Ana@x.com y ana@x.com no sean dos usuarios.
Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s.]+(\.[^@\s.]+)+$",
    ),
]
Titulo = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]
Descripcion = Annotated[str, StringConstraints(max_length=2000)]
Prioridad = Annotated[int, Field(ge=1, le=5)]
NombreEtiqueta = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, to_lower=True, min_length=1, max_length=30
    ),
]
Etiquetas = Annotated[list[NombreEtiqueta], Field(max_length=20)]


class _Entrada(BaseModel):
    """Base de los datos que manda el cliente."""

    # Un campo mal escrito da 422 en vez de ignorarse en silencio.
    model_config = ConfigDict(extra="forbid")


class _Cambios(_Entrada):
    """Base de los PATCH: todos los campos son opcionales."""

    @field_validator("*", mode="before")
    @classmethod
    def _rechazar_null(cls, valor: Any) -> Any:
        # Solo corre para los campos enviados: omitir un campo es "no lo
        # cambies", pero mandarlo en null no tiene sentido en ninguno.
        if valor is None:
            raise ValueError("no puede ser null; omití el campo para no cambiarlo")
        return valor


class UsuarioCrear(_Entrada):
    """Datos para crear un usuario."""

    nombre: Nombre
    email: Email


class UsuarioActualizar(_Cambios):
    """Cambios parciales de un usuario."""

    nombre: Nombre | None = None
    email: Email | None = None


class UsuarioLeer(BaseModel):
    """Usuario tal como lo devuelve la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    email: str


class TareaCrear(_Entrada):
    """Datos para crear una tarea."""

    titulo: Titulo
    descripcion: Descripcion = ""
    estado: Estado = Estado.PENDIENTE
    prioridad: Prioridad = 3
    usuario_id: Id
    etiquetas: Etiquetas = []


class TareaActualizar(_Cambios):
    """Cambios parciales de una tarea; `etiquetas` reemplaza la lista entera."""

    titulo: Titulo | None = None
    descripcion: Descripcion | None = None
    estado: Estado | None = None
    prioridad: Prioridad | None = None
    usuario_id: Id | None = None
    etiquetas: Etiquetas | None = None


def _a_nombre(valor: Any) -> Any:
    return valor.nombre if isinstance(valor, Etiqueta) else valor


class TareaLeer(BaseModel):
    """Tarea tal como la devuelve la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    estado: Estado
    prioridad: int
    creada_en: Annotated[datetime, AfterValidator(lambda f: f.replace(tzinfo=UTC))]
    usuario_id: int
    # Para el cliente una etiqueta es solo su nombre, no un objeto con id.
    etiquetas: list[Annotated[str, BeforeValidator(_a_nombre)]]


class Pagina(BaseModel, Generic[T]):
    """Una página de resultados con los datos para pedir las demás."""

    items: list[T]
    total: int
    page: int
    limit: int
    paginas: int


class Paginacion(BaseModel):
    """Parámetros `page` y `limit` de los listados."""

    page: int = Field(1, ge=1, le=1_000_000)
    # Con tope, para que nadie pida toda la base de una vez.
    limit: int = Field(10, ge=1, le=100)


class OrdenTareas(StrEnum):
    """Campos por los que se puede ordenar; `-` es descendente."""

    CREADA_ASC = "creada_en"
    CREADA_DESC = "-creada_en"
    PRIORIDAD_ASC = "prioridad"
    PRIORIDAD_DESC = "-prioridad"
    TITULO_ASC = "titulo"
    TITULO_DESC = "-titulo"


class FiltroTareas(Paginacion):
    """Parámetros de `GET /tareas`."""

    estado: Estado | None = None
    usuario_id: Id | None = None
    etiqueta: NombreEtiqueta | None = None
    orden: OrdenTareas = OrdenTareas.CREADA_ASC


class Error(BaseModel):
    """Cuerpo de las respuestas 404 y 409."""

    detail: str
