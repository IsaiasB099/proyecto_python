"""Calculadora de consola: bucle principal e interacción con el usuario."""

from operaciones import OPERACIONES

PALABRA_SALIR = "salir"


def quiere_salir(texto: str) -> bool:
    """Indica si el usuario escribió la palabra para salir."""
    # strip/lower para aceptar " Salir " o "SALIR" sin molestar al usuario.
    return texto.strip().lower() == PALABRA_SALIR


def pedir_numero(mensaje: str) -> float | None:
    """Pide un número hasta que sea válido. Devuelve None si el usuario sale."""
    while True:
        texto = input(mensaje)
        if quiere_salir(texto):
            return None
        try:
            # float acepta enteros y decimales; reemplazamos la coma
            # porque en español es común escribir 2,5.
            return float(texto.strip().replace(",", "."))
        except ValueError:
            print(f"'{texto}' no es un número válido. Probá de nuevo.")


def pedir_operacion() -> str | None:
    """Pide una operación válida. Devuelve None si el usuario sale."""
    simbolos = " ".join(OPERACIONES)
    while True:
        texto = input(f"Operación ({simbolos}): ").strip()
        if quiere_salir(texto):
            return None
        if texto in OPERACIONES:
            return texto
        print(f"Operación no válida. Elegí una de: {simbolos}")


def formatear(numero: float) -> str:
    """Muestra 5 en vez de 5.0 cuando el número es entero."""
    if numero.is_integer():
        return str(int(numero))
    # :.10g recorta ceros sobrantes y evita mostrar 0.30000000000000004.
    return f"{numero:.10g}"


def main() -> None:
    """Repite cálculos hasta que el usuario escriba 'salir'."""
    print("Calculadora de consola. Escribí 'salir' en cualquier momento para terminar.")
    try:
        while True:
            a = pedir_numero("Primer número: ")
            if a is None:
                break
            simbolo = pedir_operacion()
            if simbolo is None:
                break
            b = pedir_numero("Segundo número: ")
            if b is None:
                break

            try:
                resultado = OPERACIONES[simbolo](a, b)
            except ZeroDivisionError:
                # El programa no se cierra: avisamos y seguimos con otro cálculo.
                print("No se puede dividir entre cero. Probá con otro divisor.\n")
                continue

            print(f"{formatear(a)} {simbolo} {formatear(b)} = {formatear(resultado)}\n")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        print()
    print("¡Hasta luego!")


if __name__ == "__main__":
    main()
