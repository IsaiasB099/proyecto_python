# Proyecto 16: Análisis de datos con pandas

Analiza el catálogo de Netflix: limpia un CSV real, responde cinco preguntas y guarda un gráfico para cada una.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-16
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python main.py
```

Muestra las tablas en la consola, guarda el CSV limpio en `data/procesado/` y los gráficos en `figuras/`.

## Datos

`data/raw/netflix_titles.csv` tiene 7.787 títulos agregados hasta el 16 de enero de 2021. Viene de [TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2021/2021-04-20), que lo tomó de Kaggle. El programa nunca lo modifica.

## Decisiones de limpieza

| Problema | Decisión | Por qué |
|---|---|---|
| Espacios sobrantes (88 fechas) | Quitarlos primero | Impiden convertir fechas y esconden duplicados |
| Un duplicado (*Consequences*) | Eliminarlo | Solo cambia el `show_id` |
| Versiones dobladas con la misma sinopsis | Conservarlas | Son entradas distintas del catálogo |
| Fechas como texto | Convertirlas, con error si el formato es inesperado | Un error visible es mejor que un nulo silencioso |
| 10 fechas vacías | Dejarlas nulas | Cualquier relleno sería inventado |
| `duration` mezcla minutos y temporadas | Separarla en `minutos` y `temporadas` | Son unidades distintas |
| Director, elenco, país o clasificación vacíos | Marcarlos como `Sin dato` | Falta el director en casi un tercio de las filas: borrarlas sesgaría el resto |

## Conclusiones

### 1. ¿Cómo creció el catálogo por año?

![Títulos agregados por año](figuras/1_titulos_por_anio.png)

El gran salto fue entre 2016 y 2019: de 443 a 2.152 títulos agregados por año. En 2020 bajaron las películas (de 1.496 a 1.312), pero las series siguieron subiendo (de 656 a 697). 2021 no aparece porque solo hay datos de enero.

### 2. ¿Qué países producen más títulos?

![Países con más títulos](figuras/2_paises.png)

Estados Unidos participa en 3.297 títulos, el 45 % de los que informan país. India es segunda con 990, casi todos películas. En Japón y Corea del Sur, en cambio, predominan las series. Una coproducción cuenta para cada país.

### 3. ¿Qué géneros son los más comunes?

![Géneros más comunes](figuras/3_generos.png)

El orden es parecido en películas y series: internacional, drama y comedia. "Internacional" describe el origen más que el género, así que el drama es el primer género propiamente dicho (39 % de las películas y 29 % de las series).

### 4. ¿Cómo cambió la duración de las películas?

![Duración por década](figuras/4_duracion.png)

La mediana baja de 108 minutos en los 2000 a 96 en los 2010 y 94 en los 2020. Una parte se explica por los documentales, infantiles y especiales de stand-up, que pesan más en las décadas recientes. Sin ellos la baja sigue, de 114 a 103 minutos. Se omiten las décadas con menos de 50 películas.

### 5. ¿Cuánto tarda una película en llegar a Netflix?

![Antigüedad de las películas agregadas](figuras/5_demora.png)

La mediana pasó de 0 años en 2015 a 2 desde 2018. Las películas estrenadas ese año o el anterior bajaron del 90 % al 45 %, y las de 10 años o más subieron del 0 % al 22 %. Las series quedan afuera porque su `release_year` es el de la última temporada. También se descartan las películas con fecha de llegada anterior al estreno.

### Límites

Los datos son una foto del catálogo a comienzos de 2021. Los títulos que Netflix ya había retirado no figuran, así que los primeros años pueden estar subestimados. Tampoco representan al cine en general, solo a lo que Netflix ofrecía.

## Pruebas

```bash
pytest
```

## Archivos

- `main.py`: ejecuta todo el proceso.
- `src/limpieza.py`: carga y limpieza, una función por decisión.
- `src/analisis.py`: una función por pregunta.
- `src/graficos.py`: un gráfico por pregunta.
- `tests/`: pruebas de la limpieza, del análisis y del programa completo.
