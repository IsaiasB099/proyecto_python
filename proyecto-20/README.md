# Proyecto 20: Generador de informes Excel

Lee todos los CSV de ventas de una carpeta, los une, los limpia y genera un `.xlsx` con formato, resúmenes y gráficos.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-20
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python3 main.py                      # usa config.toml
python3 main.py --config otro.toml   # usa otra configuración
```

El informe queda en `salida/informe_ventas.xlsx` y reemplaza al anterior. Tiene tres hojas:

- **Datos:** todas las ventas válidas, con filtros.
- **Resumen por producto:** unidades e importe, con gráfico de barras.
- **Resumen mensual:** unidades e importe, con gráfico de líneas. Los meses sin ventas aparecen en cero.

## Formato de los CSV

Separados por comas, en UTF-8 y con estas columnas (las demás se ignoran):

| Columna | Valores aceptados |
|---|---|
| `fecha` | `AAAA-MM-DD` o `DD/MM/AAAA` |
| `producto` | Texto; `Mouse` y `mouse` cuentan como productos distintos |
| `cantidad` | Entero mayor que 0 |
| `precio_unitario` | Número sin separador de miles; hasta 2 decimales, con punto |

Las filas con algún valor vacío o inválido se descartan, y la consola informa cuántas fueron. Las ventas repetidas se conservan, porque pueden ser reales. Si a un archivo le faltan columnas, el programa dice cuáles y no genera el informe.

Los CSV de `entrada/` son inventados e incluyen 5 filas inválidas a propósito.

## Configuración

En `config.toml` se cambian la carpeta de entrada, el archivo de salida, el formato de moneda y el color de los encabezados y gráficos.

## Pruebas

```bash
pytest
```

## Archivos

- `main.py`: configuración y línea de comandos.
- `informes/lectura.py`: lectura de los CSV y validación de columnas.
- `informes/transformacion.py`: unión, limpieza y resúmenes.
- `informes/excel.py`: hojas, formato y gráficos.
- `entrada/`: CSV de ejemplo.
- `tests/`: pruebas.
