"""Ejecuta un archivo de MiniLang o abre un modo interactivo."""

import argparse
import sys
from pathlib import Path

from minilang.errores import ErrorLexico, ErrorMiniLang, mostrar_error
from minilang.evaluador import Evaluador, formatear
from minilang.lexer import tokenizar
from minilang.parser import parsear
from minilang.tokens import TipoToken


def ejecutar_archivo(ruta: Path) -> int:
    """Ejecuta un programa y devuelve el código de salida del proceso."""
    try:
        # utf-8-sig también acepta el BOM que agregan algunos editores.
        fuente = ruta.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        print(f"No se pudo leer {ruta}: {error}", file=sys.stderr)
        return 1
    try:
        Evaluador().ejecutar(parsear(fuente))
    except ErrorMiniLang as error:
        print(mostrar_error(error, fuente), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrumpido.", file=sys.stderr)
        return 130
    return 0


def esta_incompleto(fuente: str) -> bool:
    """Indica si quedaron llaves o paréntesis abiertos."""
    try:
        tipos = [token.tipo for token in tokenizar(fuente)]
    except ErrorLexico:
        # No tiene sentido pedir más líneas: que el error se muestre ya.
        return False
    return (
        tipos.count(TipoToken.LLAVE_IZQ) > tipos.count(TipoToken.LLAVE_DER)
        or tipos.count(TipoToken.PAREN_IZQ) > tipos.count(TipoToken.PAREN_DER)
    )


def leer_entrada() -> str:
    """Lee una entrada, que ocupa varias líneas si hay algo sin cerrar."""
    fuente = input(">>> ")
    while esta_incompleto(fuente):
        linea = input("... ")
        # Una línea vacía permite salir de un bloque mal escrito.
        if not linea.strip():
            break
        fuente += "\n" + linea
    return fuente


def modo_interactivo() -> int:
    """Lee, ejecuta y muestra resultados hasta recibir Ctrl+D."""
    print("MiniLang. Ctrl+D para salir.")
    evaluador = Evaluador()
    while True:
        fuente = ""
        try:
            fuente = leer_entrada()
            resultado = evaluador.ejecutar(parsear(fuente))
            if resultado is not None:
                print(formatear(resultado))
        except ErrorMiniLang as error:
            print(mostrar_error(error, fuente))
        except ValueError:
            print("El número es demasiado largo para mostrarlo.")
        except KeyboardInterrupt:
            # Corta un bucle infinito sin perder las variables ya definidas.
            print("\nInterrumpido.")
        except EOFError:
            print()
            return 0


def main() -> int:
    """Punto de entrada."""
    parser = argparse.ArgumentParser(description="Intérprete de MiniLang")
    parser.add_argument(
        "archivo", nargs="?", type=Path,
        help="programa .ml; si se omite, abre el modo interactivo",
    )
    archivo = parser.parse_args().archivo
    return modo_interactivo() if archivo is None else ejecutar_archivo(archivo)


if __name__ == "__main__":
    sys.exit(main())
