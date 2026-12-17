"""Índice invertido: construcción y persistencia en disco."""

import json
from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from buscador.ranking import calcular_normas
from buscador.texto import extraer_terminos

# Hay que subirla si cambia el formato, la normalización o la fórmula de
# pesos: un índice viejo daría resultados incorrectos sin avisar.
VERSION_FORMATO = 1


class ErrorIndice(Exception):
    """El índice no se pudo construir, guardar o cargar."""


@dataclass(frozen=True)
class Indice:
    """Índice invertido con las normas de los documentos ya calculadas."""

    documentos: list[str]
    # término -> {posición en `documentos`: frecuencia}
    postings: dict[str, dict[int, int]]
    normas: list[float]


def leer_documentos(carpeta: Path) -> Iterator[tuple[str, str]]:
    """Genera (ruta relativa, contenido) de cada .txt, incluidas las subcarpetas.

    Es un generador para no tener todo el corpus en memoria a la vez.
    """
    if not carpeta.is_dir():
        raise ErrorIndice(f"No existe la carpeta: {carpeta}")
    for ruta in sorted(carpeta.rglob("*.txt")):
        if not ruta.is_file():
            continue
        try:
            contenido = _leer_texto(ruta)
        except OSError as error:
            raise ErrorIndice(f"No se pudo leer {ruta}: {error}") from error
        yield ruta.relative_to(carpeta).as_posix(), contenido


def _leer_texto(ruta: Path) -> str:
    """Lee un archivo UTF-8 o, si no lo es, Latin-1."""
    datos = ruta.read_bytes()
    try:
        return datos.decode("utf-8-sig")
    except UnicodeDecodeError:
        # Es lo habitual en textos viejos en español, y nunca falla.
        return datos.decode("latin-1")


def construir_indice(documentos: Iterable[tuple[str, str]]) -> Indice:
    """Construye el índice a partir de pares (nombre, contenido)."""
    nombres: list[str] = []
    postings: dict[str, dict[int, int]] = {}
    # El orden por nombre es lo que hace estable el desempate del ranking.
    # Solo se retienen los conteos, no los textos.
    conteos = sorted(
        ((nombre, Counter(extraer_terminos(texto))) for nombre, texto in documentos),
        key=lambda par: par[0],
    )
    for numero, (nombre, frecuencias) in enumerate(conteos):
        nombres.append(nombre)
        for termino, frecuencia in frecuencias.items():
            postings.setdefault(termino, {})[numero] = frecuencia
    return Indice(nombres, postings, calcular_normas(postings, len(nombres)))


def indexar_carpeta(carpeta: Path) -> Indice:
    """Indexa todos los .txt de una carpeta."""
    indice = construir_indice(leer_documentos(carpeta))
    if not indice.documentos:
        raise ErrorIndice(f"No hay archivos .txt en: {carpeta}")
    return indice


def guardar_indice(indice: Indice, ruta: Path) -> None:
    """Guarda el índice en JSON."""
    datos = {
        "version": VERSION_FORMATO,
        "documentos": indice.documentos,
        "normas": indice.normas,
        # JSON solo admite claves de texto: con pares, los ids siguen siendo
        # enteros al recargar.
        "postings": {
            termino: list(frecuencias.items())
            for termino, frecuencias in indice.postings.items()
        },
    }
    # Escribir aparte y renombrar evita dejar un índice a medias si algo falla.
    temporal = ruta.with_name(ruta.name + ".tmp")
    try:
        temporal.write_text(
            json.dumps(datos, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
        temporal.replace(ruta)
    except OSError as error:
        raise ErrorIndice(f"No se pudo guardar el índice: {error}") from error


def cargar_indice(ruta: Path) -> Indice:
    """Carga un índice guardado, verificando que sea utilizable."""
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ErrorIndice(
            f"No existe el índice {ruta}. Crealo con el comando indexar."
        ) from error
    except OSError as error:
        raise ErrorIndice(f"No se pudo leer el índice: {error}") from error
    except ValueError as error:  # JSON inválido o bytes que no son UTF-8
        raise ErrorIndice(f"El índice {ruta} está dañado.") from error

    if not isinstance(datos, dict) or datos.get("version") != VERSION_FORMATO:
        raise ErrorIndice(
            f"{ruta} no es un índice compatible. Volvé a generarlo con indexar."
        )
    try:
        indice = Indice(
            documentos=datos["documentos"],
            postings={
                termino: {doc: frecuencia for doc, frecuencia in pares}
                for termino, pares in datos["postings"].items()
            },
            normas=datos["normas"],
        )
        ids_validos = range(len(indice.documentos))
        consistente = len(indice.normas) == len(indice.documentos) and all(
            doc in ids_validos and frecuencia >= 1 and indice.normas[doc] > 0
            for frecuencias in indice.postings.values()
            for doc, frecuencia in frecuencias.items()
        )
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise ErrorIndice(f"El índice {ruta} está dañado.") from error
    if not consistente:
        raise ErrorIndice(f"El índice {ruta} está dañado.")
    return indice
