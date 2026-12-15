"""Conversor de unidades: menú de consola."""

from conversiones import CATEGORIAS, buscar_unidad, convertir

OPCION_SALIR = "0"


def pedir_categoria() -> str | None:
    """Muestra el menú y devuelve la categoría elegida, o None para salir."""
    # Las opciones salen de la tabla: una categoría nueva aparece sola acá.
    opciones = {str(i): nombre for i, nombre in enumerate(CATEGORIAS, start=1)}
    while True:
        print("\n=== Conversor de unidades ===")
        for numero, nombre in opciones.items():
            print(f"{numero}. {nombre.capitalize()}")
        print(f"{OPCION_SALIR}. Salir")

        eleccion = input("Elegí una opción: ").strip()
        if eleccion == OPCION_SALIR:
            return None
        if eleccion in opciones:
            return opciones[eleccion]
        print(f"'{eleccion}' no es una opción válida.")


def pedir_unidad(categoria: str, mensaje: str) -> str:
    """Pide una unidad hasta que exista en la categoría."""
    while True:
        try:
            return buscar_unidad(categoria, input(mensaje))
        except ValueError as error:
            print(error)


def pedir_valor() -> float:
    """Pide un número hasta que sea válido. Acepta coma o punto decimal."""
    while True:
        texto = input("Valor: ").strip()
        try:
            return float(texto.replace(",", "."))
        except ValueError:
            print(f"'{texto}' no es un número. Probá de nuevo.")


def hacer_conversion(categoria: str) -> None:
    """Pide los datos de una conversión y muestra el resultado."""
    print(f"Unidades: {', '.join(CATEGORIAS[categoria])}")
    origen = pedir_unidad(categoria, "Unidad de origen: ")
    destino = pedir_unidad(categoria, "Unidad de destino: ")
    valor = pedir_valor()
    try:
        resultado = convertir(categoria, origen, destino, valor)
    except ValueError as error:
        print(error)
        return
    # La z evita mostrar "-0.00" cuando un negativo muy chico se redondea a 0.
    print(f"{valor:g} {origen} = {resultado:z.2f} {destino}")


def main() -> None:
    """Repite el menú hasta que el usuario elija salir."""
    try:
        while (categoria := pedir_categoria()) is not None:
            hacer_conversion(categoria)
        print("¡Hasta luego!")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        print("\n¡Hasta luego!")


if __name__ == "__main__":
    main()
