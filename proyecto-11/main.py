"""Punto de entrada del gestor de gastos."""

import sys
from pathlib import Path

from gastos import interfaz
from gastos.almacenamiento import (
    ArchivoCorruptoError,
    cargar_movimientos,
    guardar_movimientos,
)
from gastos.gestor import Gestor
from gastos.modelos import Tipo

# Relativa a este archivo para que funcione desde cualquier carpeta.
RUTA_MOVIMIENTOS = Path(__file__).parent / "data" / "movimientos.csv"


def registrar(gestor: Gestor, tipo: Tipo) -> None:
    """Pide un movimiento, lo agrega y lo guarda en el momento."""
    gestor.agregar(interfaz.pedir_movimiento(tipo, gestor.categorias))
    try:
        guardar_movimientos(RUTA_MOVIMIENTOS, gestor.movimientos)
    except OSError as error:
        # Sigue en memoria, así que el próximo guardado también lo incluye.
        interfaz.mostrar_mensaje(
            f"Aviso: no se pudo guardar en el archivo ({error}). "
            "Se va a reintentar con el próximo registro."
        )
    else:
        interfaz.mostrar_mensaje("Movimiento guardado.")


def ver_resumen(gestor: Gestor) -> None:
    """Pide un mes y muestra su resumen."""
    anio, mes = interfaz.pedir_mes()
    interfaz.mostrar_resumen(anio, mes, gestor.resumen_mensual(anio, mes))


def ver_filtrados(gestor: Gestor) -> None:
    """Pide los filtros y muestra los movimientos que los cumplen."""
    desde, hasta, categoria = interfaz.pedir_filtros(gestor.categorias)
    try:
        encontrados = gestor.filtrar(desde, hasta, categoria)
    except ValueError as error:
        interfaz.mostrar_mensaje(f"Error: {error}")
    else:
        interfaz.mostrar_movimientos(encontrados)


def ejecutar_menu(gestor: Gestor) -> None:
    """Atiende las opciones del menú hasta que se elija salir."""
    while True:
        match interfaz.pedir_opcion():
            case "1":
                registrar(gestor, Tipo.GASTO)
            case "2":
                registrar(gestor, Tipo.INGRESO)
            case "3":
                ver_resumen(gestor)
            case "4":
                ver_filtrados(gestor)
            case "5":
                return
            case _:
                interfaz.mostrar_mensaje("Error: elegí una opción del 1 al 5.")


def main() -> int:
    """Carga los datos y abre el menú. Devuelve el código de salida."""
    try:
        gestor = Gestor(cargar_movimientos(RUTA_MOVIMIENTOS))
    except (ArchivoCorruptoError, OSError) as error:
        # Se sale sin seguir: el próximo guardado pisaría datos que quizás
        # se puedan recuperar a mano.
        interfaz.mostrar_mensaje(f"Error al cargar los movimientos: {error}")
        interfaz.mostrar_mensaje(f"Revisá el archivo: {RUTA_MOVIMIENTOS}")
        return 1

    try:
        ejecutar_menu(gestor)
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        interfaz.mostrar_mensaje("")
    interfaz.mostrar_mensaje("¡Hasta luego!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
