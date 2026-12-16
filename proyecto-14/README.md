# Proyecto 14: CLI de notas con SQLite

Programa de consola para guardar notas con etiquetas en una base SQLite. Permite agregarlas, listarlas, buscarlas, etiquetarlas y borrarlas.

## Instalación

Python 3.11 o superior. `pytest` solo hace falta para las pruebas.

```bash
cd proyecto-14
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python -m notas add "Comprar pan" --tag casa --tag urgente
python -m notas list
python -m notas search pan                # por texto
python -m notas search --tag casa         # por etiqueta
python -m notas search pan --tag casa     # ambas condiciones
python -m notas tag 1 compras semanal     # agrega etiquetas a la nota 1
python -m notas delete 1                  # borra sin pedir confirmación
```

La base y sus tablas se crean solas en `notas.db`, en la carpeta actual. Para usar otro archivo, `--db` va antes del subcomando: `python -m notas --db trabajo.db list`.

Si el texto empieza con un guion, hay que poner `--` antes: `python -m notas add -- "-5 grados"`.

Códigos de salida: `0` si todo salió bien, `1` si la nota no existe o falla la base, y `2` si los argumentos no son válidos.

## Detalles

- Las etiquetas se guardan en minúsculas y sin espacios en los extremos. Repetir una no da error.
- La búsqueda por texto no distingue mayúsculas, salvo en letras con tilde y ñ: `árbol` no encuentra `Árbol`. Es una limitación del `LIKE` de SQLite.
- Cada etiqueta pertenece a una sola nota (relación uno a muchos).

## Pruebas

```bash
pytest
```

## Archivos

- `schema.sql`: tablas `notas` y `etiquetas`.
- `notas/db.py`: conexión y creación del esquema.
- `notas/repositorio.py`: operaciones y consultas SQL.
- `notas/cli.py`: subcomandos y salida por pantalla.
- `notas/__main__.py`: permite usar `python -m notas`.
- `tests/`: pruebas con la base en memoria.
