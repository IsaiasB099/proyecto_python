"""Nodos del árbol de sintaxis abstracta (AST).

Son inmutables: el parser los crea y el evaluador solo los lee.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from minilang.tokens import TipoToken


@dataclass(frozen=True)
class Nodo(ABC):
    """Base de todos los nodos; guarda la posición para informar errores."""

    linea: int
    columna: int

    @abstractmethod
    def __str__(self) -> str:
        """Forma prefija, p. ej. (+ 2 (* 3 4)): deja a la vista la estructura."""


class Expresion(Nodo):
    """Nodo que produce un valor."""


class Sentencia(Nodo):
    """Nodo que hace algo."""


def _unir(sentencias: tuple[Sentencia, ...]) -> str:
    return "{" + " ".join(str(s) for s in sentencias) + "}"


# --- Expresiones ---


@dataclass(frozen=True)
class Literal(Expresion):
    """Número o booleano escrito en el programa."""

    valor: int | float | bool

    def __str__(self) -> str:
        return str(self.valor).lower()


@dataclass(frozen=True)
class Variable(Expresion):
    """Lectura de una variable."""

    nombre: str

    def __str__(self) -> str:
        return self.nombre


@dataclass(frozen=True)
class Unaria(Expresion):
    """Operador con un operando: -x, +x, not x."""

    operador: TipoToken
    operando: Expresion

    def __str__(self) -> str:
        return f"({self.operador.value} {self.operando})"


@dataclass(frozen=True)
class Binaria(Expresion):
    """Operador con dos operandos. Su posición es la del operador."""

    operador: TipoToken
    izquierda: Expresion
    derecha: Expresion

    def __str__(self) -> str:
        return f"({self.operador.value} {self.izquierda} {self.derecha})"


# --- Sentencias ---


@dataclass(frozen=True)
class Asignacion(Sentencia):
    """nombre = expresión"""

    nombre: str
    expresion: Expresion

    def __str__(self) -> str:
        return f"(= {self.nombre} {self.expresion})"


@dataclass(frozen=True)
class Imprimir(Sentencia):
    """print(expresión)"""

    expresion: Expresion

    def __str__(self) -> str:
        return f"(print {self.expresion})"


@dataclass(frozen=True)
class SentenciaExpresion(Sentencia):
    """Expresión suelta; permite usar el intérprete como calculadora."""

    expresion: Expresion

    def __str__(self) -> str:
        return str(self.expresion)


@dataclass(frozen=True)
class Si(Sentencia):
    """if condición { ... } else { ... }"""

    condicion: Expresion
    entonces: tuple[Sentencia, ...]
    sino: tuple[Sentencia, ...]

    def __str__(self) -> str:
        sino = f" {_unir(self.sino)}" if self.sino else ""
        return f"(if {self.condicion} {_unir(self.entonces)}{sino})"


@dataclass(frozen=True)
class Mientras(Sentencia):
    """while condición { ... }"""

    condicion: Expresion
    cuerpo: tuple[Sentencia, ...]

    def __str__(self) -> str:
        return f"(while {self.condicion} {_unir(self.cuerpo)})"


@dataclass(frozen=True)
class Programa(Nodo):
    """Raíz del árbol."""

    sentencias: tuple[Sentencia, ...]

    def __str__(self) -> str:
        return "\n".join(str(s) for s in self.sentencias)
