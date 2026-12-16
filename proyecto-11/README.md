# Proyecto 11: Gestor de gastos personales

Programa de consola para registrar gastos e ingresos, ver un resumen mensual por categoría con el balance y filtrar movimientos por fecha y categoría. Los datos se guardan en un archivo CSV.

- Los montos son siempre positivos, con hasta 2 decimales y sin separador de miles: `1500` o `1500,50`. El tipo de movimiento define si suma o resta.
- Las fechas van como `AAAA-MM-DD` y los rangos incluyen ambos extremos.
- Las categorías son libres y no distinguen mayúsculas: "Comida" y "comida" se suman juntas.
- Cada movimiento se guarda apenas se registra.
- Si el CSV está dañado, el programa indica el problema y se cierra sin modificarlo.

## Instalación

Python 3.11 o superior. `pytest` solo hace falta para las pruebas.

```bash
cd proyecto-11
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python main.py
```

## Pruebas

```bash
pytest
```

## Archivos

- `main.py`: menú, conexión entre módulos y manejo de errores.
- `gastos/modelos.py`: la clase `Movimiento` y sus validaciones.
- `gastos/gestor.py`: la clase `Gestor`, con los filtros y el resumen.
- `gastos/almacenamiento.py`: lectura y escritura del CSV.
- `gastos/interfaz.py`: entrada y salida por consola.
- `data/movimientos.csv`: los movimientos. Se genera solo y no se sube al repositorio.
- `tests/`: pruebas de la lógica.
