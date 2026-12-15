# Proyecto 03: Conversor de unidades

Convierte valores entre unidades desde un menú de consola y muestra el resultado con 2 decimales.

| Categoría | Unidades |
|---|---|
| Temperatura | C, F, K |
| Longitud | mm, cm, m, km, in, ft, mi |
| Peso | mg, g, kg, t, oz, lb |

- Las unidades se pueden escribir en mayúsculas o minúsculas.
- El valor acepta coma o punto decimal (`2,5` o `2.5`), sin separador de miles.
- Si la unidad no existe, muestra las opciones válidas y vuelve a preguntar.
- No acepta longitudes ni pesos negativos, ni temperaturas por debajo del cero absoluto.

## Instalación

Python 3.11 o superior. No usa dependencias externas, así que no hay nada que instalar.

## Cómo correrlo

```bash
cd proyecto-03
python3 main.py
```

## Archivos

- `conversiones.py`: tablas de unidades y cálculo.
- `main.py`: menú y entrada del usuario.
