"""Entrada y salida por consola: el único módulo con input y print."""

from collections.abc import Callable, Sequence
from datetime import date, datetime
from decimal import Decimal
from typing import TypeVar

from gastos.gestor import ResumenMensual
from gastos.modelos import (
    Movimiento,
    Tipo,
    formatear_monto,
    normalizar_categoria,
    parsear_fecha,
    parsear_monto,
)

T = TypeVar("T")

MENU = """
=== Gastos personales ===
1. Registrar gasto
2. Registrar ingreso
3. Resumen mensual
4. Filtrar movimientos
5. Salir"""


def mostrar_mensaje(texto: str) -> None:
    """Muestra un aviso."""
    print(texto)


def pedir_opcion() -> str:
    """Muestra el menú y devuelve la opción elegida."""
    print(MENU)
    return input("Opción: ").strip()


def _pedir(mensaje: str, convertir: Callable[[str], T]) -> T:
    """Repite la pregunta hasta que `convertir` acepte la respuesta."""
    while True:
        try:
            return convertir(input(mensaje))
        except ValueError as error:
            print(f"Error: {error}")


def _convertir_categoria(texto: str) -> str:
    """Normaliza la categoría y rechaza la vacía."""
    categoria = normalizar_categoria(texto)
    if not categoria:
        raise ValueError("la categoría no puede estar vacía.")
    return categoria


def _convertir_mes(texto: str) -> tuple[int, int]:
    """Convierte AAAA-MM en año y mes; vacío es el mes actual."""
    if not texto.strip():
        hoy = date.today()
        return hoy.year, hoy.month
    try:
        fecha = datetime.strptime(texto.strip(), "%Y-%m")
    except ValueError:
        raise ValueError("el mes no existe o no tiene el formato AAAA-MM.") from None
    return fecha.year, fecha.month


def _fecha_opcional(texto: str) -> date | None:
    """Convierte una fecha; vacío es None."""
    return parsear_fecha(texto) if texto.strip() else None


def _mostrar_categorias(categorias: Sequence[str]) -> None:
    """Recuerda las categorías usadas, para no crear variantes sin querer."""
    if categorias:
        print(f"Categorías usadas: {', '.join(categorias)}")


def pedir_movimiento(tipo: Tipo, categorias: Sequence[str]) -> Movimiento:
    """Pide los datos de un movimiento."""
    monto = _pedir("Monto: ", parsear_monto)
    _mostrar_categorias(categorias)
    categoria = _pedir("Categoría: ", _convertir_categoria)
    fecha = _pedir("Fecha (AAAA-MM-DD, Enter = hoy): ", _fecha_opcional)
    descripcion = input("Descripción (opcional): ")
    return Movimiento(tipo, monto, categoria, fecha or date.today(), descripcion)


def pedir_mes() -> tuple[int, int]:
    """Pide un mes y devuelve el año y el mes."""
    return _pedir("Mes (AAAA-MM, Enter = actual): ", _convertir_mes)


def pedir_filtros(
    categorias: Sequence[str],
) -> tuple[date | None, date | None, str | None]:
    """Pide fecha inicial, fecha final y categoría, todas opcionales."""
    print("Dejá vacío lo que no quieras filtrar.")
    desde = _pedir("Desde (AAAA-MM-DD): ", _fecha_opcional)
    hasta = _pedir("Hasta (AAAA-MM-DD): ", _fecha_opcional)
    _mostrar_categorias(categorias)
    categoria = normalizar_categoria(input("Categoría: "))
    return desde, hasta, categoria or None


def mostrar_movimientos(movimientos: Sequence[Movimiento]) -> None:
    """Muestra un movimiento por línea."""
    if not movimientos:
        print("\nNo hay movimientos con esos filtros.")
        return
    print(f"\nMovimientos encontrados: {len(movimientos)}")
    for movimiento in movimientos:
        print(movimiento)


def _mostrar_grupo(titulo: str, totales: dict[str, Decimal], total: Decimal) -> None:
    """Muestra los totales por categoría, de mayor a menor."""
    print(f"\n{titulo}")
    for categoria, monto in sorted(totales.items(), key=lambda par: -par[1]):
        print(f"  {categoria:<20} {formatear_monto(monto):>20}")
    print(f"  {'Total':<20} {formatear_monto(total):>20}")


def mostrar_resumen(anio: int, mes: int, resumen: ResumenMensual) -> None:
    """Muestra ingresos, gastos y balance de un mes."""
    print(f"\n=== Resumen de {anio:04d}-{mes:02d} ===")
    _mostrar_grupo("Ingresos", resumen.ingresos, resumen.total_ingresos)
    _mostrar_grupo("Gastos", resumen.gastos, resumen.total_gastos)
    print(f"\n{'Balance':<22} {formatear_monto(resumen.balance):>20}")
