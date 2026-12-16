"""Estado y reglas del tres en raya. No imprime ni pide datos."""

TAMANO = 3
VACIA = " "
FICHAS = ("X", "O")

Casilla = tuple[int, int]


class JugadaInvalida(ValueError):
    """La jugada no respeta las reglas."""


def rival(ficha: str) -> str:
    """Devuelve la ficha contraria."""
    return "O" if ficha == "X" else "X"


def _calcular_lineas() -> list[list[Casilla]]:
    """Arma las 8 líneas ganadoras: 3 filas, 3 columnas y 2 diagonales."""
    indices = range(TAMANO)
    filas = [[(f, c) for c in indices] for f in indices]
    columnas = [[(f, c) for f in indices] for c in indices]
    diagonales = [
        [(i, i) for i in indices],
        [(i, TAMANO - 1 - i) for i in indices],
    ]
    return filas + columnas + diagonales


# Se calculan una sola vez porque minimax las consulta miles de veces.
LINEAS = _calcular_lineas()


class Tablero:
    """Tablero de 3x3. Las filas y columnas van de 0 a 2."""

    def __init__(self) -> None:
        # Una lista nueva por fila: [[VACIA] * 3] * 3 repetiría la misma lista
        # y marcar una casilla la marcaría en las tres filas.
        self._casillas = [[VACIA] * TAMANO for _ in range(TAMANO)]

    @classmethod
    def desde_filas(cls, *filas: str) -> "Tablero":
        """Crea un tablero ya empezado: desde_filas("XO ", " X ", "  O")."""
        if len(filas) != TAMANO or any(len(fila) != TAMANO for fila in filas):
            raise ValueError("el tablero debe ser de 3x3")
        if not set("".join(filas)) <= {VACIA, *FICHAS}:
            raise ValueError("solo se admiten X, O y espacios")
        tablero = cls()
        # No usa jugar(): rechazaría las fichas que se leen después de
        # completarse una línea, aunque la posición sea válida.
        tablero._casillas = [list(fila) for fila in filas]
        return tablero

    def ver(self, fila: int, columna: int) -> str:
        """Devuelve la ficha de una casilla, o VACIA."""
        return self._casillas[fila][columna]

    def jugar(self, fila: int, columna: int, ficha: str) -> None:
        """Coloca una ficha o lanza JugadaInvalida."""
        if ficha not in FICHAS:
            raise JugadaInvalida(f"la ficha {ficha!r} no existe")
        # Sin este control, un índice -1 sería válido para Python y marcaría
        # la última casilla.
        if not (0 <= fila < TAMANO and 0 <= columna < TAMANO):
            raise JugadaInvalida("la casilla está fuera del tablero")
        if self.terminado():
            raise JugadaInvalida("la partida ya terminó")
        if self._casillas[fila][columna] != VACIA:
            raise JugadaInvalida("la casilla está ocupada")
        self._casillas[fila][columna] = ficha

    def deshacer(self, fila: int, columna: int) -> None:
        """Vacía una casilla. Le permite a la IA probar jugadas sin copiar."""
        self._casillas[fila][columna] = VACIA

    def casillas_libres(self) -> list[Casilla]:
        """Devuelve las casillas vacías, de izquierda a derecha y hacia abajo."""
        return [
            (f, c)
            for f, fila in enumerate(self._casillas)
            for c, valor in enumerate(fila)
            if valor == VACIA
        ]

    def ganador(self) -> str | None:
        """Devuelve la ficha que completó una línea, o None."""
        for linea in LINEAS:
            fichas = {self._casillas[f][c] for f, c in linea}
            # Un conjunto de un solo elemento indica tres casillas iguales.
            if len(fichas) == 1 and VACIA not in fichas:
                return fichas.pop()
        return None

    def hay_empate(self) -> bool:
        """Indica si el tablero está lleno y nadie ganó."""
        return not self.casillas_libres() and self.ganador() is None

    def terminado(self) -> bool:
        """Indica si la partida acabó, por victoria o por empate."""
        return self.ganador() is not None or not self.casillas_libres()

    def estado(self) -> tuple[str, ...]:
        """Devuelve una copia inmutable, que sirve como clave de diccionario."""
        return tuple(valor for fila in self._casillas for valor in fila)
