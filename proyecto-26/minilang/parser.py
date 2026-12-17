"""Parser descendente recursivo: convierte los tokens en un AST.

Gramática (cada regla es un método; las de más abajo ligan más fuerte):

    programa    → sentencias FIN
    sentencias  → (sentencia (SEPARADOR+ sentencia)*)?
    sentencia   → si | mientras | "print" "(" expresion ")"
                | IDENT "=" expresion | expresion
    si          → "if" expresion bloque ("else" (si | bloque))?
    mientras    → "while" expresion bloque
    bloque      → "{" sentencias "}"

    expresion   → y ("or" y)*
    y           → no ("and" no)*
    no          → "not" no | comparacion
    comparacion → suma (("==" | "!=" | "<" | "<=" | ">" | ">=") suma)*
    suma        → producto (("+" | "-") producto)*
    producto    → unario (("*" | "/" | "%") unario)*
    unario      → ("-" | "+") unario | primario
    primario    → NUMERO | "true" | "false" | IDENT | "(" expresion ")"
"""

from collections.abc import Callable

from minilang.ast_nodos import (
    Asignacion,
    Binaria,
    Expresion,
    Imprimir,
    Literal,
    Mientras,
    Programa,
    Sentencia,
    SentenciaExpresion,
    Si,
    Unaria,
    Variable,
)
from minilang.errores import ErrorSintaxis
from minilang.lexer import tokenizar
from minilang.tokens import TipoToken, Token

_T = TipoToken

_COMPARADORES = (
    _T.IGUAL, _T.DISTINTO, _T.MENOR, _T.MENOR_IGUAL, _T.MAYOR, _T.MAYOR_IGUAL,
)


def _describir(token: Token) -> str:
    """Texto legible de un token para los mensajes de error."""
    if token.tipo in (_T.SEPARADOR, _T.FIN):
        return token.tipo.value
    return f"'{token.tipo.value if token.valor is None else token.valor}'"


class Parser:
    """Consume los tokens de izquierda a derecha, sin retroceder."""

    def __init__(self, tokens: list[Token]) -> None:
        self._tokens = tokens
        self._pos = 0

    def parsear(self) -> Programa:
        """Devuelve el AST del programa completo."""
        try:
            sentencias = self._sentencias(_T.FIN)
        except RecursionError:
            # Cada nivel de anidamiento usa la pila de Python, que es finita.
            token = self._actual
            raise ErrorSintaxis(
                "código demasiado anidado", token.linea, token.columna
            ) from None
        return Programa(1, 1, sentencias)

    # --- Sentencias ---

    def _sentencias(self, cierre: TipoToken) -> tuple[Sentencia, ...]:
        """Lee sentencias hasta `cierre`, sin consumirlo."""
        sentencias: list[Sentencia] = []
        self._saltar_separadores()
        while self._actual.tipo not in (cierre, _T.FIN):
            sentencias.append(self._sentencia())
            if self._actual.tipo not in (cierre, _T.SEPARADOR):
                raise self._error("se esperaba el fin de la sentencia")
            self._saltar_separadores()
        return tuple(sentencias)

    def _sentencia(self) -> Sentencia:
        token = self._actual
        match token.tipo:
            case _T.IF:
                return self._si()
            case _T.WHILE:
                self._avanzar()
                condicion = self._expresion()
                return Mientras(token.linea, token.columna, condicion, self._bloque())
            case _T.PRINT:
                self._avanzar()
                self._esperar(_T.PAREN_IZQ)
                expresion = self._expresion()
                self._esperar(_T.PAREN_DER)
                return Imprimir(token.linea, token.columna, expresion)
            # Un nombre puede iniciar una asignación o una expresión: hay que
            # mirar un token más adelante para saber cuál de las dos es.
            case _T.IDENTIFICADOR if self._tokens[self._pos + 1].tipo is _T.ASIGNAR:
                self._avanzar()
                self._avanzar()
                return Asignacion(
                    token.linea, token.columna, str(token.valor), self._expresion()
                )
            case _:
                return SentenciaExpresion(
                    token.linea, token.columna, self._expresion()
                )

    def _si(self) -> Si:
        token = self._avanzar()
        condicion = self._expresion()
        entonces = self._bloque()
        sino: tuple[Sentencia, ...] = ()
        if self._sigue_else():
            self._saltar_separadores()
            self._avanzar()
            # "else if" es un if común guardado dentro del else.
            es_si = self._actual.tipo is _T.IF
            sino = (self._si(),) if es_si else self._bloque()
        return Si(token.linea, token.columna, condicion, entonces, sino)

    def _sigue_else(self) -> bool:
        """Indica si hay un else, aunque esté en una línea posterior."""
        pos = self._pos
        while self._tokens[pos].tipo is _T.SEPARADOR:
            pos += 1
        return self._tokens[pos].tipo is _T.ELSE

    def _bloque(self) -> tuple[Sentencia, ...]:
        self._esperar(_T.LLAVE_IZQ)
        sentencias = self._sentencias(_T.LLAVE_DER)
        self._esperar(_T.LLAVE_DER)
        return sentencias

    # --- Expresiones, de menor a mayor precedencia ---

    def _expresion(self) -> Expresion:
        return self._binaria(self._y, _T.OR)

    def _y(self) -> Expresion:
        return self._binaria(self._no, _T.AND)

    def _no(self) -> Expresion:
        if self._actual.tipo is _T.NOT:
            token = self._avanzar()
            return Unaria(token.linea, token.columna, token.tipo, self._no())
        return self._comparacion()

    def _comparacion(self) -> Expresion:
        return self._binaria(self._suma, *_COMPARADORES)

    def _suma(self) -> Expresion:
        return self._binaria(self._producto, _T.MAS, _T.MENOS)

    def _producto(self) -> Expresion:
        return self._binaria(self._unario, _T.POR, _T.DIVIDIDO, _T.MODULO)

    def _binaria(
        self, operando: Callable[[], Expresion], *operadores: TipoToken
    ) -> Expresion:
        """Lee operandos del nivel siguiente unidos por `operadores`."""
        izquierda = operando()
        # Con un bucle, 10 - 4 - 3 se agrupa como (10 - 4) - 3. Con recursión
        # a la derecha quedaría 10 - (4 - 3), que da otro resultado.
        while self._actual.tipo in operadores:
            token = self._avanzar()
            izquierda = Binaria(
                token.linea, token.columna, token.tipo, izquierda, operando()
            )
        return izquierda

    def _unario(self) -> Expresion:
        if self._actual.tipo in (_T.MENOS, _T.MAS):
            token = self._avanzar()
            return Unaria(token.linea, token.columna, token.tipo, self._unario())
        return self._primario()

    def _primario(self) -> Expresion:
        token = self._actual
        match token.tipo:
            case _T.NUMERO:
                self._avanzar()
                return Literal(token.linea, token.columna, token.valor)
            case _T.TRUE | _T.FALSE:
                self._avanzar()
                return Literal(token.linea, token.columna, token.tipo is _T.TRUE)
            case _T.IDENTIFICADOR:
                self._avanzar()
                return Variable(token.linea, token.columna, str(token.valor))
            case _T.PAREN_IZQ:
                self._avanzar()
                # Recursión mutua: vuelve al nivel más bajo de precedencia.
                # El paréntesis no necesita nodo: ya quedó en la forma del árbol.
                expresion = self._expresion()
                self._esperar(_T.PAREN_DER)
                return expresion
            case _:
                raise self._error("se esperaba una expresión")

    # --- Utilidades ---

    @property
    def _actual(self) -> Token:
        return self._tokens[self._pos]

    def _avanzar(self) -> Token:
        """Consume el token actual y lo devuelve."""
        token = self._actual
        self._pos += 1
        return token

    def _esperar(self, tipo: TipoToken) -> None:
        if self._actual.tipo is not tipo:
            raise self._error(f"se esperaba '{tipo.value}'")
        self._avanzar()

    def _saltar_separadores(self) -> None:
        while self._actual.tipo is _T.SEPARADOR:
            self._avanzar()

    def _error(self, mensaje: str) -> ErrorSintaxis:
        token = self._actual
        return ErrorSintaxis(
            f"{mensaje}, pero se encontró {_describir(token)}",
            token.linea,
            token.columna,
        )


def parsear(fuente: str) -> Programa:
    """Atajo: del texto al AST."""
    return Parser(tokenizar(fuente)).parsear()
