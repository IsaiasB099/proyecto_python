"""Lista de tareas en consola. Los datos viven solo en memoria."""

from tareas import Tarea, agregar, completar, eliminar, listar

MENU = """
1. Agregar tarea
2. Ver todas
3. Ver pendientes
4. Ver completadas
5. Completar tarea
6. Eliminar tarea
0. Salir"""


def mostrar(tareas: list[Tarea], completada: bool | None = None) -> None:
    """Muestra las tareas numeradas, filtradas por estado si se indica."""
    filas = listar(tareas, completada)
    if not filas:
        print("No hay tareas para mostrar.")
        return
    for numero, tarea in filas:
        marca = "x" if tarea["completada"] else " "
        print(f"{numero}. [{marca}] {tarea['titulo']}")


def pedir_numero(mensaje: str) -> int:
    """Pide un número de tarea. Lanza ValueError si no es un entero."""
    texto = input(mensaje).strip()
    try:
        return int(texto)
    except ValueError:
        # Se cambia el mensaje de int(), que está en inglés y es técnico.
        raise ValueError(f"'{texto}' no es un número entero.") from None


def ejecutar(opcion: str, tareas: list[Tarea]) -> None:
    """Ejecuta una opción del menú. Lanza ValueError si algo no es válido."""
    if opcion == "1":
        tarea = agregar(tareas, input("Título: "))
        print(f"Agregada: {tarea['titulo']}")
    elif opcion == "2":
        mostrar(tareas)
    elif opcion == "3":
        mostrar(tareas, completada=False)
    elif opcion == "4":
        mostrar(tareas, completada=True)
    elif opcion in ("5", "6"):
        # Se muestra la lista antes de preguntar para que los números estén a la
        # vista; después de eliminar, las tareas siguientes se renumeran.
        mostrar(tareas)
        if not tareas:
            return
        if opcion == "5":
            tarea = completar(tareas, pedir_numero("Número a completar: "))
            print(f"Completada: {tarea['titulo']}")
        else:
            tarea = eliminar(tareas, pedir_numero("Número a eliminar: "))
            print(f"Eliminada: {tarea['titulo']}")
    else:
        raise ValueError(f"'{opcion}' no es una opción del menú.")


def main() -> None:
    """Muestra el menú hasta que el usuario elija salir."""
    tareas: list[Tarea] = []
    print("=== Lista de tareas ===")
    try:
        while True:
            print(MENU)
            opcion = input("Opción: ").strip()
            if opcion == "0":
                break
            try:
                ejecutar(opcion, tareas)
            except ValueError as error:
                # Un solo lugar para los errores: se avisa y se vuelve al menú.
                print(f"Error: {error}")
        print("¡Hasta luego!")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        print("\n¡Hasta luego!")


if __name__ == "__main__":
    main()
