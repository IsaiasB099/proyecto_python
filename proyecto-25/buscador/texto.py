"""Normalización de texto: de una cadena cruda a términos indexables."""

import re
import unicodedata
from collections.abc import Iterable, Iterator

# Van sin tildes porque el filtro se aplica después de normalizar.
STOPWORDS: frozenset[str] = frozenset(
    """
    a al algo algun alguna algunas alguno algunos ante antes aquel aquella
    aquellas aquellos aqui asi aun aunque cada como con contra cual cuales
    cuando de del desde donde dos e el ella ellas ellos en entre era eran es
    esa esas ese eso esos esta estan estas este esto estos fue fueron ha han
    hasta hay la las le les lo los mas me mi mientras mis mucho muchos muy ni
    no nos o otra otras otro otros para pero poco por porque pues que quien
    quienes se sea segun ser si sin sobre solo son su sus tal tambien tan
    tanto te tiene tienen toda todas todo todos tu tus u un una unas uno unos
    y ya yo
    """.split()
)

# Todas las marcas diacríticas salvo la virgulilla que sigue a una n: en
# español la ñ es otra letra ("año" no es "ano"), no una n acentuada.
_DIACRITICOS = re.compile(r"(?<!n)\u0303|[\u0300-\u0302\u0304-\u036f]")

# \w incluye el guion bajo, que acá es un separador más.
_TOKEN = re.compile(r"[^\W_]+")


def normalizar(texto: str) -> str:
    """Pasa a minúsculas y quita las tildes, conservando la ñ."""
    # NFD separa cada letra de su tilde, y así se puede borrar solo la tilde.
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    return unicodedata.normalize("NFC", _DIACRITICOS.sub("", descompuesto))


def tokenizar(texto: str) -> Iterator[str]:
    """Genera las palabras y los números del texto, en orden."""
    return (hallazgo.group() for hallazgo in _TOKEN.finditer(texto))


def filtrar_stopwords(tokens: Iterable[str]) -> Iterator[str]:
    """Descarta las palabras que aparecen en casi cualquier texto."""
    return (token for token in tokens if token not in STOPWORDS)


def extraer_terminos(texto: str) -> Iterator[str]:
    """Compone los pasos anteriores.

    Documentos y consultas pasan por esta misma función: si se normalizaran
    distinto, los términos no coincidirían nunca.
    """
    return filtrar_stopwords(tokenizar(normalizar(texto)))
