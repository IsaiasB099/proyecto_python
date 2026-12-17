"""Tipos de token y la estructura que los representa."""

from dataclasses import dataclass
from enum import Enum


class TipoToken(Enum):
    """Categorías de token. El valor es el texto que se muestra en los errores."""

    NUMERO = "número"
    IDENTIFICADOR = "identificador"

    # Palabras reservadas
    TRUE = "true"
    FALSE = "false"
    IF = "if"
    ELSE = "else"
    WHILE = "while"
    PRINT = "print"
    AND = "and"
    OR = "or"
    NOT = "not"

    # Operadores
    MAS = "+"
    MENOS = "-"
    POR = "*"
    DIVIDIDO = "/"
    MODULO = "%"
    ASIGNAR = "="
    IGUAL = "=="
    DISTINTO = "!="
    MENOR = "<"
    MENOR_IGUAL = "<="
    MAYOR = ">"
    MAYOR_IGUAL = ">="

    # Puntuación
    PAREN_IZQ = "("
    PAREN_DER = ")"
    LLAVE_IZQ = "{"
    LLAVE_DER = "}"
    SEPARADOR = "fin de línea"
    FIN = "fin del programa"


@dataclass(frozen=True)
class Token:
    """Unidad mínima del lenguaje, con su posición (desde 1) en el texto."""

    tipo: TipoToken
    linea: int
    columna: int
    # Solo lo usan los números (su valor) y los identificadores (su nombre).
    valor: int | float | str | None = None


_T = TipoToken

PALABRAS_RESERVADAS: dict[str, TipoToken] = {
    t.value: t
    for t in (
        _T.TRUE, _T.FALSE, _T.IF, _T.ELSE, _T.WHILE,
        _T.PRINT, _T.AND, _T.OR, _T.NOT,
    )
}

SIMBOLOS: dict[str, TipoToken] = {
    t.value: t
    for t in (
        _T.MAS, _T.MENOS, _T.POR, _T.DIVIDIDO, _T.MODULO, _T.ASIGNAR,
        _T.IGUAL, _T.DISTINTO, _T.MENOR, _T.MENOR_IGUAL, _T.MAYOR,
        _T.MAYOR_IGUAL, _T.PAREN_IZQ, _T.PAREN_DER, _T.LLAVE_IZQ, _T.LLAVE_DER,
    )
}
SIMBOLOS[";"] = TipoToken.SEPARADOR
