# Proyecto 27: CLI publicable como paquete

El programa de notas del proyecto 14 convertido en un paquete instalable. Agrega el comando `notas`, que guarda notas con etiquetas en una base SQLite y funciona desde cualquier carpeta.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-27
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

## Cómo correrlo

```bash
notas add "Comprar pan" --tag casa --tag urgente
notas list
notas search pan                # por texto
notas search --tag casa         # por etiqueta
notas search pan --tag casa     # ambas condiciones
notas tag 1 compras semanal     # agrega etiquetas a la nota 1
notas delete 1                  # borra sin pedir confirmación
notas --version
notas --help
```

La base se crea sola en `~/.local/share/notas/notas.db`, o en `$XDG_DATA_HOME/notas/` si esa variable está definida. Para usar otro archivo, `--db` va antes del subcomando. Sirve también para abrir una base del proyecto 14: `notas --db ../proyecto-14/notas.db list`.

Si el texto empieza con un guion, hay que poner `--` antes: `notas add -- "-5 grados"`.

Códigos de salida: `0` si todo salió bien, `1` si la nota no existe o falla la base, y `2` si los argumentos no son válidos.

## Desarrollo

```bash
pip install -e ".[dev]"   # modo editable: los cambios se ven sin reinstalar
ruff check .
ruff format --check .
mypy
pytest                    # falla si la cobertura baja del 80 %
python -m build           # genera el .whl y el .tar.gz en dist/
```

GitHub Actions ejecuta estos mismos controles con Python 3.11 y 3.14 cuando cambia esta carpeta. El workflow está en `.github/workflows/ci.yml`, en la raíz del repositorio, porque GitHub no lee los que están en subcarpetas.

Para sacar una versión nueva: cambiar `version` en `pyproject.toml` y anotar los cambios en `CHANGELOG.md`.

## Archivos

- `pyproject.toml`: metadatos, dependencias, comando y configuración de las herramientas.
- `src/notas/nucleo.py`: conexión, esquema y consultas SQL.
- `src/notas/cli.py`: subcomandos y salida por pantalla.
- `src/notas/__main__.py`: permite usar `python -m notas`.
- `src/notas/schema.sql`: tablas `notas` y `etiquetas`.
- `src/notas/py.typed`: indica a `mypy` que el paquete trae anotaciones de tipos.
- `tests/`: pruebas del núcleo y de la CLI.
