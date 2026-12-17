"""Errores del lenguaje, siempre con la posición donde ocurrieron."""


class ErrorMiniLang(Exception):
    """Base común: permite capturar cualquier error del lenguaje de una vez."""

    etiqueta = "Error"

    def __init__(self, mensaje: str, linea: int, columna: int) -> None:
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.linea = linea
        self.columna = columna

    def __str__(self) -> str:
        return (
            f"{self.etiqueta} en línea {self.linea}, "
            f"columna {self.columna}: {self.mensaje}"
        )


class ErrorLexico(ErrorMiniLang):
    """El texto contiene algo que no forma un token válido."""

    etiqueta = "Error léxico"


class ErrorSintaxis(ErrorMiniLang):
    """Los tokens son válidos, pero no están en un orden permitido."""

    etiqueta = "Error de sintaxis"


class ErrorEjecucion(ErrorMiniLang):
    """El programa está bien escrito, pero falla al ejecutarse."""

    etiqueta = "Error de ejecución"


def mostrar_error(error: ErrorMiniLang, fuente: str) -> str:
    """Devuelve el error junto a la línea culpable y una marca debajo."""
    # split("\n") y no splitlines(): el lexer solo cuenta "\n" como fin de línea.
    linea = fuente.split("\n")[error.linea - 1].rstrip("\r")
    # Los tabs se copian para que la marca quede alineada con el texto.
    sangria = "".join("\t" if c == "\t" else " " for c in linea[: error.columna - 1])
    return f"{error}\n    {linea}\n    {sangria}^"
