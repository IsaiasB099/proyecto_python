"""Analizador de texto en consola."""

import sys
from pathlib import Path

from analisis import Resultado, analizar, cargar_stopwords, mas_frecuentes

# Relativa a este archivo para que funcione desde cualquier carpeta.
RUTA_STOPWORDS = Path(__file__).parent / "stopwords_es.txt"


def pedir_ruta() -> Path:
    """Toma la ruta del primer argumento o, si falta, la pide."""
    if len(sys.argv) > 1:
        texto = sys.argv[1]
    else:
        texto = input("Ruta del archivo .txt: ").strip()
    if not texto:
        # Path("") equivale a la carpeta actual y daría un error confuso.
        raise ValueError("Tenés que indicar un archivo.")
    # La terminal expande "~" en los argumentos, pero input() no.
    return Path(texto).expanduser()


def analizar_archivo(ruta: Path) -> Resultado:
    """Abre el archivo y lo analiza línea a línea."""
    # utf-8-sig descarta la marca BOM que traen los libros de Project
    # Gutenberg; si no, quedaría pegada a la primera palabra.
    with ruta.open(encoding="utf-8-sig") as archivo:
        return analizar(archivo)


def mostrar(resultado: Resultado, top: list[tuple[str, int]]) -> None:
    """Muestra el informe."""
    print(f"Líneas:            {resultado.lineas}")
    print(f"Palabras:          {resultado.palabras}")
    print(f"Palabras únicas:   {resultado.unicas}")
    print(f"Longitud media:    {resultado.longitud_media:.2f}")
    print("\nPalabras más frecuentes (sin stopwords):")
    if not top:
        print("  (ninguna)")
        return
    ancho = max(len(palabra) for palabra, _ in top)
    for puesto, (palabra, veces) in enumerate(top, start=1):
        print(f"{puesto:>3}. {palabra:<{ancho}}  {veces}")


def main() -> int:
    """Analiza el archivo indicado. Devuelve el código de salida."""
    try:
        ruta = pedir_ruta()
        resultado = analizar_archivo(ruta)
        stopwords = cargar_stopwords(RUTA_STOPWORDS)
    except FileNotFoundError as error:
        print(f"Error: no existe el archivo '{error.filename}'.")
        return 1
    except IsADirectoryError as error:
        print(f"Error: '{error.filename}' es una carpeta, no un archivo.")
        return 1
    except UnicodeDecodeError:
        # Va antes que ValueError porque es una subclase suya.
        print("Error: el archivo no es texto UTF-8. Convertilo y probá de nuevo.")
        return 1
    except ValueError as error:
        print(f"Error: {error}")
        return 1
    except OSError as error:
        print(f"Error: no se pudo leer el archivo ({error}).")
        return 1
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        print("\n¡Hasta luego!")
        return 1

    print(f"=== Análisis de {ruta.name} ===")
    mostrar(resultado, mas_frecuentes(resultado.frecuencias, stopwords))
    return 0


if __name__ == "__main__":
    sys.exit(main())
