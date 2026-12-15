"""Generador de contraseñas en consola."""

from collections.abc import Callable

from generador import (
    CANTIDAD_MAXIMA,
    LONGITUD_MAXIMA,
    LONGITUD_MINIMA,
    generar_varias,
    validar_cantidad,
    validar_longitud,
)


def pedir_entero(
    mensaje: str, por_defecto: int, validar: Callable[[int], None]
) -> int:
    """Pide un entero hasta que sea válido. Enter devuelve el valor por defecto."""
    while True:
        texto = input(f"{mensaje} [{por_defecto}]: ").strip()
        if not texto:
            return por_defecto
        try:
            numero = int(texto)
        except ValueError:
            print(f"Error: '{texto}' no es un número entero.")
            continue
        try:
            # Se valida acá para avisar enseguida, sin esperar a que el usuario
            # responda el resto de las preguntas.
            validar(numero)
        except ValueError as error:
            print(f"Error: {error}")
            continue
        return numero


def pedir_si_no(mensaje: str, por_defecto: bool = True) -> bool:
    """Pide una respuesta de sí o no. Enter devuelve el valor por defecto."""
    ayuda = "S/n" if por_defecto else "s/N"
    while True:
        respuesta = input(f"{mensaje} [{ayuda}]: ").strip().lower()
        if not respuesta:
            return por_defecto
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("Error: respondé 's' o 'n'.")


def pedir_tipos() -> dict[str, bool]:
    """Pregunta qué tipos de caracteres usar, hasta que haya al menos uno."""
    while True:
        # Las claves coinciden con los parámetros de generar_varias, para poder
        # pasarlas con **.
        tipos = {
            "mayusculas": pedir_si_no("¿Mayúsculas?"),
            "minusculas": pedir_si_no("¿Minúsculas?"),
            "numeros": pedir_si_no("¿Números?"),
            "simbolos": pedir_si_no("¿Símbolos?"),
        }
        if any(tipos.values()):
            return tipos
        print("Error: hay que activar al menos un tipo de carácter.")


def main() -> None:
    """Genera contraseñas hasta que el usuario no quiera más."""
    print("=== Generador de contraseñas ===")
    try:
        while True:
            longitud = pedir_entero(
                f"Longitud ({LONGITUD_MINIMA}-{LONGITUD_MAXIMA})",
                16,
                validar_longitud,
            )
            tipos = pedir_tipos()
            cantidad = pedir_entero(
                f"Cantidad (1-{CANTIDAD_MAXIMA})", 1, validar_cantidad
            )
            print()
            for contrasena in generar_varias(cantidad, longitud, **tipos):
                print(contrasena)
            print()
            if not pedir_si_no("¿Generar más?", por_defecto=False):
                break
        print("¡Hasta luego!")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        print("\n¡Hasta luego!")


if __name__ == "__main__":
    main()
