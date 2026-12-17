"""Evaluador: recorre el AST y ejecuta el programa."""

import operator
from collections.abc import Callable

from minilang.ast_nodos import (
    Asignacion,
    Binaria,
    Expresion,
    Imprimir,
    Literal,
    Mientras,
    Nodo,
    Programa,
    Sentencia,
    SentenciaExpresion,
    Si,
    Unaria,
    Variable,
)
from minilang.errores import ErrorEjecucion
from minilang.parser import parsear
from minilang.tokens import TipoToken

Valor = int | float | bool

_T = TipoToken

# Operadores que solo aceptan números.
_NUMERICOS: dict[TipoToken, Callable[[Valor, Valor], Valor]] = {
    _T.MAS: operator.add,
    _T.MENOS: operator.sub,
    _T.POR: operator.mul,
    _T.DIVIDIDO: operator.truediv,
    _T.MODULO: operator.mod,
    _T.MENOR: operator.lt,
    _T.MENOR_IGUAL: operator.le,
    _T.MAYOR: operator.gt,
    _T.MAYOR_IGUAL: operator.ge,
}


def formatear(valor: Valor) -> str:
    """Escribe un valor como se escribe en el lenguaje (true, no True)."""
    return str(valor).lower() if isinstance(valor, bool) else str(valor)


def _error(mensaje: str, nodo: Nodo) -> ErrorEjecucion:
    return ErrorEjecucion(mensaje, nodo.linea, nodo.columna)


class Evaluador:
    """Ejecuta programas; las variables se conservan entre ejecuciones."""

    def __init__(self, salida: Callable[[str], None] = print) -> None:
        # La salida se recibe por parámetro para poder capturarla en las pruebas.
        self._salida = salida
        self.variables: dict[str, Valor] = {}

    def ejecutar(self, programa: Programa) -> Valor | None:
        """Ejecuta todo; devuelve el valor si lo último fue una expresión."""
        resultado: Valor | None = None
        for sentencia in programa.sentencias:
            try:
                resultado = self._ejecutar_sentencia(sentencia)
            except RecursionError:
                raise _error("código demasiado anidado", sentencia) from None
        return resultado

    def _ejecutar_bloque(self, sentencias: tuple[Sentencia, ...]) -> None:
        for sentencia in sentencias:
            self._ejecutar_sentencia(sentencia)

    def _ejecutar_sentencia(self, sentencia: Sentencia) -> Valor | None:
        match sentencia:
            case Asignacion(nombre=nombre, expresion=expresion):
                self.variables[nombre] = self._evaluar(expresion)
            case Imprimir(expresion=expresion):
                self._salida(self._a_texto(self._evaluar(expresion), sentencia))
            case Si(condicion=condicion, entonces=entonces, sino=sino):
                rama = entonces if self._evaluar_booleano(condicion) else sino
                self._ejecutar_bloque(rama)
            case Mientras(condicion=condicion, cuerpo=cuerpo):
                while self._evaluar_booleano(condicion):
                    self._ejecutar_bloque(cuerpo)
            case SentenciaExpresion(expresion=expresion):
                return self._evaluar(expresion)
            case _:
                raise TypeError(f"sentencia sin implementar: {sentencia!r}")
        return None

    def _evaluar(self, expresion: Expresion) -> Valor:
        match expresion:
            case Literal(valor=valor):
                return valor
            case Variable(nombre=nombre):
                if nombre not in self.variables:
                    raise _error(f"la variable '{nombre}' no está definida", expresion)
                return self.variables[nombre]
            case Unaria(operador=_T.NOT, operando=operando):
                return not self._evaluar_booleano(operando)
            case Unaria(operador=operador, operando=operando):
                valor = self._evaluar(operando)
                self._exigir_numeros(expresion, operador, valor)
                return -valor if operador is _T.MENOS else valor
            # and/or van aparte porque no siempre evalúan el lado derecho:
            # así "n != 0 and 10 / n > 1" no divide por cero.
            case Binaria(operador=_T.AND, izquierda=izq, derecha=der):
                return self._evaluar_booleano(izq) and self._evaluar_booleano(der)
            case Binaria(operador=_T.OR, izquierda=izq, derecha=der):
                return self._evaluar_booleano(izq) or self._evaluar_booleano(der)
            case Binaria(izquierda=izq, derecha=der):
                return self._operar(expresion, self._evaluar(izq), self._evaluar(der))
            case _:
                raise TypeError(f"expresión sin implementar: {expresion!r}")

    def _operar(self, nodo: Binaria, izq: Valor, der: Valor) -> Valor:
        if nodo.operador in (_T.IGUAL, _T.DISTINTO):
            # En Python True == 1; acá mezclar tipos se considera un error.
            if isinstance(izq, bool) != isinstance(der, bool):
                raise _error("no se puede comparar un número con un booleano", nodo)
            return (izq == der) == (nodo.operador is _T.IGUAL)

        self._exigir_numeros(nodo, nodo.operador, izq, der)
        try:
            return _NUMERICOS[nodo.operador](izq, der)
        except ZeroDivisionError:
            raise _error("división por cero", nodo) from None
        except OverflowError:
            raise _error("el resultado es demasiado grande", nodo) from None

    def _evaluar_booleano(self, expresion: Expresion) -> bool:
        valor = self._evaluar(expresion)
        if not isinstance(valor, bool):
            raise _error("se esperaba un booleano, pero es un número", expresion)
        return valor

    @staticmethod
    def _exigir_numeros(nodo: Nodo, operador: TipoToken, *valores: Valor) -> None:
        # Hay que descartar bool a mano porque en Python es subclase de int.
        if any(isinstance(v, bool) for v in valores):
            raise _error(f"el operador '{operador.value}' necesita números", nodo)

    @staticmethod
    def _a_texto(valor: Valor, nodo: Nodo) -> str:
        try:
            return formatear(valor)
        except ValueError:
            # Python limita los dígitos al convertir un entero a texto.
            raise _error("el número es demasiado largo para mostrarlo", nodo) from None


def evaluar(fuente: str) -> Valor | None:
    """Atajo: ejecuta un texto con un evaluador nuevo."""
    return Evaluador().ejecutar(parsear(fuente))
