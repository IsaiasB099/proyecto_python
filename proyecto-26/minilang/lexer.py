"""Analizador léxico: convierte el texto del programa en una lista de tokens."""

from minilang.errores import ErrorLexico
from minilang.tokens import PALABRAS_RESERVADAS, SIMBOLOS, TipoToken, Token


def _es_digito(c: str) -> bool:
    # str.isdigit() acepta caracteres como "²", que int() no puede convertir.
    return "0" <= c <= "9"


def _inicia_nombre(c: str) -> bool:
    return c.isalpha() or c == "_"


class Lexer:
    """Recorre el texto una sola vez, carácter por carácter."""

    def __init__(self, fuente: str) -> None:
        self._fuente = fuente
        self._pos = 0
        self._linea = 1
        self._columna = 1
        self._parentesis = 0

    def tokenizar(self) -> list[Token]:
        """Devuelve todos los tokens; el último siempre es FIN."""
        tokens: list[Token] = []
        while self._pos < len(self._fuente):
            token = self._siguiente()
            if token is not None:
                tokens.append(token)
        tokens.append(Token(TipoToken.FIN, self._linea, self._columna))
        return tokens

    def _siguiente(self) -> Token | None:
        """Lee un token, o devuelve None si lo leído no produce ninguno."""
        c = self._fuente[self._pos]
        linea, columna = self._linea, self._columna

        if c == "\n":
            self._consumir(1)
            # Dentro de paréntesis la expresión puede seguir en otra línea.
            if self._parentesis:
                return None
            return Token(TipoToken.SEPARADOR, linea, columna)
        if c.isspace():
            self._consumir(1)
            return None
        if c == "#":
            while self._actual() not in ("", "\n"):
                self._consumir(1)
            return None
        if _es_digito(c):
            return self._numero()
        if _inicia_nombre(c):
            return self._nombre()

        # Primero los de dos caracteres: si no, "<=" se leería como "<" y "=".
        for largo in (2, 1):
            texto = self._fuente[self._pos : self._pos + largo]
            tipo = SIMBOLOS.get(texto)
            if tipo is not None:
                # len(texto) y no largo: al final del texto el recorte es más corto.
                self._consumir(len(texto))
                self._contar_parentesis(tipo)
                return Token(tipo, linea, columna)
        raise ErrorLexico(f"carácter inesperado {c!r}", linea, columna)

    def _numero(self) -> Token:
        inicio, linea, columna = self._pos, self._linea, self._columna
        self._consumir_digitos()
        es_decimal = self._actual() == "."
        if es_decimal:
            self._consumir(1)
            if not _es_digito(self._actual()):
                raise ErrorLexico(
                    "faltan dígitos después del punto", self._linea, self._columna
                )
            self._consumir_digitos()
        # "12abc" casi seguro es un error de tipeo, no un número y un nombre.
        if _inicia_nombre(self._actual()):
            raise ErrorLexico(
                "un nombre no puede empezar con un número", linea, columna
            )
        texto = self._fuente[inicio : self._pos]
        try:
            valor = float(texto) if es_decimal else int(texto)
        except ValueError:
            # Python limita la cantidad de dígitos al convertir texto a entero.
            raise ErrorLexico("número demasiado largo", linea, columna) from None
        return Token(TipoToken.NUMERO, linea, columna, valor)

    def _nombre(self) -> Token:
        inicio, linea, columna = self._pos, self._linea, self._columna
        while _inicia_nombre(self._actual()) or _es_digito(self._actual()):
            self._consumir(1)
        texto = self._fuente[inicio : self._pos]
        if texto in PALABRAS_RESERVADAS:
            return Token(PALABRAS_RESERVADAS[texto], linea, columna)
        return Token(TipoToken.IDENTIFICADOR, linea, columna, texto)

    def _contar_parentesis(self, tipo: TipoToken) -> None:
        if tipo is TipoToken.PAREN_IZQ:
            self._parentesis += 1
        elif tipo is TipoToken.PAREN_DER:
            # Un ")" de más lo informa el parser; acá solo evitamos negativos.
            self._parentesis = max(0, self._parentesis - 1)

    def _actual(self) -> str:
        """Carácter actual, o cadena vacía si se terminó el texto."""
        return self._fuente[self._pos : self._pos + 1]

    def _consumir_digitos(self) -> None:
        while _es_digito(self._actual()):
            self._consumir(1)

    def _consumir(self, cantidad: int) -> None:
        """Avanza manteniendo al día la línea y la columna."""
        for _ in range(cantidad):
            if self._fuente[self._pos] == "\n":
                self._linea += 1
                self._columna = 1
            else:
                self._columna += 1
            self._pos += 1


def tokenizar(fuente: str) -> list[Token]:
    """Atajo para tokenizar un texto completo."""
    return Lexer(fuente).tokenizar()
