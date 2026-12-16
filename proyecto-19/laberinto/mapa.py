"""Carga del laberinto y su lectura como grafo."""

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

PARED = "#"
INICIO = "S"
FIN = "E"
LIBRE = " "

# (fila, columna): el mismo orden en que se indexa la matriz.
Celda = tuple[int, int]

DIRECCIONES: tuple[Celda, ...] = ((-1, 0), (0, 1), (1, 0), (0, -1))


class ErrorMapa(ValueError):
    """El texto no describe un laberinto válido."""


@dataclass(frozen=True)
class Resultado:
    """Lo que devuelve una búsqueda; `camino` es None si no hay ruta."""

    camino: list[Celda] | None
    explorados: int

    @property
    def longitud(self) -> int | None:
        """Cantidad de pasos del camino (celdas menos una)."""
        return None if self.camino is None else len(self.camino) - 1


class Mapa:
    """Matriz de caracteres vista como grafo: cada celda libre es un nodo."""

    def __init__(self, texto: str) -> None:
        # Solo se quitan líneas vacías en los bordes: los espacios son celdas.
        lineas = texto.strip("\r\n").splitlines()
        ancho = max((len(linea) for linea in lineas), default=0)
        # Muchos editores borran los espacios finales; completar con pared
        # mantiene la matriz rectangular sin abrir pasillos que nadie dibujó.
        self.filas: list[str] = [linea.ljust(ancho, PARED) for linea in lineas]
        self._validar_caracteres()
        self.inicio: Celda = self._buscar_unica(INICIO)
        self.fin: Celda = self._buscar_unica(FIN)

    @classmethod
    def desde_archivo(cls, ruta: Path) -> "Mapa":
        """Lee un laberinto de un archivo de texto."""
        # utf-8-sig tolera el BOM que agregan algunos editores de Windows.
        return cls(ruta.read_text(encoding="utf-8-sig"))

    def _validar_caracteres(self) -> None:
        validos = {PARED, INICIO, FIN, LIBRE}
        for num_fila, fila in enumerate(self.filas, start=1):
            for num_col, caracter in enumerate(fila, start=1):
                if caracter not in validos:
                    raise ErrorMapa(
                        f"carácter {caracter!r} no reconocido "
                        f"en la línea {num_fila}, columna {num_col}"
                    )

    def _buscar_unica(self, marca: str) -> Celda:
        """Ubica una marca que tiene que aparecer exactamente una vez."""
        celdas = [
            (f, c)
            for f, fila in enumerate(self.filas)
            for c, caracter in enumerate(fila)
            if caracter == marca
        ]
        if len(celdas) != 1:
            raise ErrorMapa(
                f"tiene que haber exactamente una {marca!r} y hay {len(celdas)}"
            )
        return celdas[0]

    def es_transitable(self, celda: Celda) -> bool:
        """Indica si la celda está dentro del mapa y no es pared."""
        fila, col = celda
        # El control de límites es necesario: un índice negativo no falla en
        # Python, sino que leería la celda del borde opuesto.
        return (
            0 <= fila < len(self.filas)
            and 0 <= col < len(self.filas[0])
            and self.filas[fila][col] != PARED
        )

    def vecinos(self, celda: Celda) -> Iterator[Celda]:
        """Genera las celdas transitables contiguas, sin diagonales."""
        fila, col = celda
        for d_fila, d_col in DIRECCIONES:
            vecina = (fila + d_fila, col + d_col)
            if self.es_transitable(vecina):
                yield vecina


def reconstruir_camino(previos: dict[Celda, Celda | None], fin: Celda) -> list[Celda]:
    """Sigue los `previos` desde el fin hasta el inicio y da vuelta la lista."""
    camino: list[Celda] = []
    actual: Celda | None = fin
    while actual is not None:
        camino.append(actual)
        actual = previos[actual]
    camino.reverse()
    return camino
