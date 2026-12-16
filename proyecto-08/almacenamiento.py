"""Carga y guardado de los contactos en un archivo JSON."""

import json
from pathlib import Path

# Cada nombre apunta a sus datos: {"Ana": {"telefono": "...", "correo": "..."}}
Contactos = dict[str, dict[str, str]]

CAMPOS = ("telefono", "correo")


class ArchivoCorruptoError(Exception):
    """El archivo existe, pero su contenido no es una libreta válida."""


def es_libreta(datos: object) -> bool:
    """Indica si los datos tienen la estructura esperada."""
    return isinstance(datos, dict) and all(
        isinstance(contacto, dict)
        and all(isinstance(contacto.get(campo), str) for campo in CAMPOS)
        for contacto in datos.values()
    )


def cargar(ruta: Path) -> Contactos:
    """Lee los contactos. Si el archivo no existe, lo crea vacío.

    Lanza ArchivoCorruptoError si el contenido no sirve, sin modificarlo.
    """
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        guardar(ruta, {})
        return {}
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        # UnicodeDecodeError aparece si el archivo ni siquiera es texto UTF-8.
        raise ArchivoCorruptoError(f"{ruta.name} no es un JSON válido.") from error
    # Un JSON puede ser válido y no ser una libreta, por ejemplo una lista.
    if not es_libreta(datos):
        raise ArchivoCorruptoError(f"{ruta.name} no tiene el formato de la libreta.")
    return datos


def guardar(ruta: Path, contactos: Contactos) -> None:
    """Guarda los contactos, reemplazando el contenido anterior."""
    # Se escribe aparte y después se reemplaza: si algo falla a mitad de la
    # escritura, el archivo original queda intacto.
    temporal = ruta.with_name(ruta.name + ".tmp")
    # ensure_ascii=False deja las tildes y la ñ legibles en el archivo.
    texto = json.dumps(contactos, ensure_ascii=False, indent=2)
    temporal.write_text(texto, encoding="utf-8")
    temporal.replace(ruta)
