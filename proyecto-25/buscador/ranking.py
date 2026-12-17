"""Ponderación TF-IDF y ranking por similitud coseno."""

from __future__ import annotations

import heapq
import math
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    # indice.py usa las fórmulas de este módulo: importarlo también en
    # ejecución armaría un ciclo, y acá solo hace falta para los tipos.
    from buscador.indice import Indice


class Resultado(NamedTuple):
    """Documento encontrado y su similitud con la consulta, entre 0 y 1."""

    documento: str
    puntaje: float


def peso_tf(frecuencia: int) -> float:
    """Amortigua la frecuencia: repetir 10 veces no es 10 veces más relevante."""
    return 1 + math.log(frecuencia)


def calcular_idf(total_documentos: int, documentos_con_termino: int) -> float:
    """Da más peso a los términos raros.

    El suavizado evita que un término presente en todos los documentos valga 0.
    """
    return math.log((1 + total_documentos) / (1 + documentos_con_termino)) + 1


def calcular_normas(
    postings: Mapping[str, Mapping[int, int]], total_documentos: int
) -> list[float]:
    """Calcula la longitud del vector TF-IDF de cada documento."""
    cuadrados = [0.0] * total_documentos
    for frecuencias in postings.values():
        idf = calcular_idf(total_documentos, len(frecuencias))
        for documento, frecuencia in frecuencias.items():
            cuadrados[documento] += (peso_tf(frecuencia) * idf) ** 2
    return [math.sqrt(suma) for suma in cuadrados]


def buscar(indice: Indice, terminos: Iterable[str], k: int = 5) -> list[Resultado]:
    """Devuelve los k documentos más parecidos a la consulta, de mayor a menor.

    Los términos que no están en el índice se ignoran. Los empates se ordenan
    por nombre de documento.
    """
    if k < 1:
        raise ValueError("k debe ser mayor o igual que 1")

    total = len(indice.documentos)
    productos: defaultdict[int, float] = defaultdict(float)
    cuadrados_consulta = 0.0

    # Se recorre por término y no por documento: los que no comparten ninguna
    # palabra con la consulta tienen coseno 0 y ni siquiera se visitan.
    for termino, frecuencia_consulta in Counter(terminos).items():
        frecuencias = indice.postings.get(termino)
        if not frecuencias:
            continue
        idf = calcular_idf(total, len(frecuencias))
        peso_consulta = peso_tf(frecuencia_consulta) * idf
        cuadrados_consulta += peso_consulta**2
        for documento, frecuencia in frecuencias.items():
            productos[documento] += peso_consulta * peso_tf(frecuencia) * idf

    norma_consulta = math.sqrt(cuadrados_consulta)
    # Los ids siguen el orden alfabético de los nombres y nlargest es estable,
    # así que recorrerlos ordenados alcanza para desempatar por nombre.
    puntajes = (
        # El redondeo de los flotantes puede dar 1.0000000000000002.
        (documento, min(1.0, producto / (norma_consulta * indice.normas[documento])))
        for documento, producto in sorted(productos.items())
    )
    mejores = heapq.nlargest(k, puntajes, key=lambda par: par[1])
    return [Resultado(indice.documentos[doc], puntaje) for doc, puntaje in mejores]
