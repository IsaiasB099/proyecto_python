# Proyecto 12: Organizador automático de archivos

Programa de consola que ordena los archivos de una carpeta en subcarpetas por tipo: Imágenes, Documentos, Videos y Otros.

- Ordena solo los archivos sueltos de la carpeta: no entra en las subcarpetas.
- Ignora los archivos ocultos y los enlaces simbólicos.
- Nunca sobrescribe: si el nombre ya existe en el destino, agrega `_1`, `_2`, etc.
- Si un archivo no se puede mover, lo informa y sigue con los demás.

## Instalación

Python 3.11 o superior. `pytest` solo hace falta para las pruebas.

```bash
cd proyecto-12
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

Conviene simular primero, porque no hay opción de deshacer:

```bash
python -m organizador ~/Descargas --dry-run
python -m organizador ~/Descargas
```

Opciones:

- `--dry-run`: muestra qué haría, sin mover nada ni escribir en el log.
- `--reglas RUTA`: usa otro archivo de reglas.
- `--log RUTA`: usa otro archivo de registro.

Códigos de salida: `0` si todo salió bien, `1` si hubo errores al ordenar y `2` si los argumentos o las reglas no son válidos.

## Reglas

`reglas.json` indica qué extensiones van a cada carpeta. Se puede editar para agregar carpetas o extensiones:

```json
{
  "Música": [".mp3", ".flac"]
}
```

Las extensiones llevan punto, no distinguen mayúsculas y no se pueden repetir. Lo que no coincide con ninguna regla va a `Otros`.

## Pruebas

```bash
pytest
```

## Archivos

- `organizador/cli.py`: argumentos, mensajes y configuración del log.
- `organizador/reglas.py`: lectura y validación de las reglas.
- `organizador/mover.py`: planificación y ejecución de los movimientos.
- `organizador/__main__.py`: permite usar `python -m organizador`.
- `reglas.json`: extensiones de cada carpeta.
- `organizador.log`: registro de movimientos. Se genera solo y no se sube al repositorio.
- `tests/`: pruebas con carpetas temporales.
