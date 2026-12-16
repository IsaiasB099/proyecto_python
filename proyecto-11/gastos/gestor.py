"""Lógica del gestor: agregar, filtrar y resumir movimientos."""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from gastos.modelos import Movimiento, Tipo, normalizar_categoria


@dataclass(frozen=True)
class ResumenMensual:
    """Totales de un mes, agrupados por categoría."""

    ingresos: dict[str, Decimal]
    gastos: dict[str, Decimal]

    @property
    def total_ingresos(self) -> Decimal:
        """Suma de todos los ingresos."""
        return sum(self.ingresos.values(), Decimal(0))

    @property
    def total_gastos(self) -> Decimal:
        """Suma de todos los gastos."""
        return sum(self.gastos.values(), Decimal(0))

    @property
    def balance(self) -> Decimal:
        """Ingresos menos gastos."""
        return self.total_ingresos - self.total_gastos


class Gestor:
    """Guarda los movimientos en memoria y responde consultas sobre ellos."""

    def __init__(self, movimientos: Iterable[Movimiento] = ()) -> None:
        """Crea el gestor, opcionalmente con movimientos ya cargados."""
        self._movimientos = list(movimientos)

    @property
    def movimientos(self) -> tuple[Movimiento, ...]:
        """Los movimientos, en el orden en que se registraron."""
        # Una tupla evita que desde afuera se modifique la lista interna.
        return tuple(self._movimientos)

    @property
    def categorias(self) -> list[str]:
        """Las categorías usadas, sin repetir y en orden alfabético."""
        return sorted({m.categoria for m in self._movimientos})

    def agregar(self, movimiento: Movimiento) -> None:
        """Suma un movimiento."""
        self._movimientos.append(movimiento)

    def filtrar(
        self,
        desde: date | None = None,
        hasta: date | None = None,
        categoria: str | None = None,
    ) -> list[Movimiento]:
        """Devuelve los movimientos que cumplen los filtros, por fecha.

        Los extremos del rango se incluyen y None significa "sin filtro".
        """
        if desde is not None and hasta is not None and desde > hasta:
            raise ValueError("la fecha inicial es posterior a la final.")
        if categoria is not None:
            categoria = normalizar_categoria(categoria)
        encontrados = [
            m
            for m in self._movimientos
            if (desde is None or m.fecha >= desde)
            and (hasta is None or m.fecha <= hasta)
            and (categoria is None or m.categoria == categoria)
        ]
        return sorted(encontrados, key=lambda m: m.fecha)

    def resumen_mensual(self, anio: int, mes: int) -> ResumenMensual:
        """Agrupa por categoría los movimientos de un mes."""
        # defaultdict arranca cada categoría nueva en Decimal(0).
        totales: dict[Tipo, defaultdict[str, Decimal]] = {
            tipo: defaultdict(Decimal) for tipo in Tipo
        }
        for m in self._movimientos:
            if (m.fecha.year, m.fecha.month) == (anio, mes):
                totales[m.tipo][m.categoria] += m.monto
        return ResumenMensual(
            ingresos=dict(totales[Tipo.INGRESO]),
            gastos=dict(totales[Tipo.GASTO]),
        )
