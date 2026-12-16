"""Las cinco preguntas: cada función recibe los datos limpios y devuelve una tabla."""

import pandas as pd

from src.limpieza import SIN_DATO

PELICULA = "Movie"
SERIE = "TV Show"


def _separar_lista(df: pd.DataFrame, columna: str) -> pd.DataFrame:
    """Devuelve una fila por cada valor de una columna con listas "a, b, c"."""
    filas = df.assign(**{columna: df[columna].str.split(",")}).explode(columna)
    filas[columna] = filas[columna].str.strip()
    # Algunas listas terminan en coma y dejan un valor vacío al separarlas.
    return filas[filas[columna] != ""]


def _solo_anios_completos(df: pd.DataFrame) -> pd.DataFrame:
    """Descarta el último año de incorporación si los datos no lo cubren entero."""
    ultima = df["date_added"].max()
    if ultima.month == 12:
        return df
    # Un año a medias se vería como una caída que no existió.
    return df[df["anio_agregado"] < ultima.year]


def titulos_por_anio(df: pd.DataFrame) -> pd.DataFrame:
    """Pregunta 1: títulos agregados por año, separados por tipo."""
    datos = _solo_anios_completos(df.dropna(subset=["anio_agregado"]))
    tabla = datos.groupby(["anio_agregado", "type"]).size().unstack(fill_value=0)
    # Se agregan los años sin títulos para que el eje no los saltee.
    anios = range(int(tabla.index.min()), int(tabla.index.max()) + 1)
    return tabla.reindex(index=anios, columns=[PELICULA, SERIE], fill_value=0)


def paises_con_mas_titulos(df: pd.DataFrame, cantidad: int = 10) -> pd.DataFrame:
    """Pregunta 2: países con más títulos, separados por tipo."""
    # Una coproducción cuenta una vez para cada país que participó.
    datos = _separar_lista(df[df["country"] != SIN_DATO], "country")
    tabla = datos.groupby(["country", "type"])["show_id"].nunique().unstack(fill_value=0)
    tabla = tabla.reindex(columns=[PELICULA, SERIE], fill_value=0)
    orden = tabla.sum(axis=1).sort_values(ascending=False).index
    return tabla.loc[orden].head(cantidad)


def generos_mas_comunes(df: pd.DataFrame, cantidad: int = 8) -> pd.DataFrame:
    """Pregunta 3: géneros más comunes y su porcentaje dentro de cada tipo."""
    datos = _separar_lista(df, "listed_in")
    conteo = (
        datos.groupby(["type", "listed_in"])
        .agg(titulos=("show_id", "nunique"))
        .reset_index()
    )
    # El porcentaje permite comparar tipos con cantidades muy distintas. Suma más
    # de 100 porque un título puede tener varios géneros.
    total_por_tipo = conteo["type"].map(df["type"].value_counts())
    conteo["porcentaje"] = conteo["titulos"] / total_por_tipo * 100
    conteo = conteo.sort_values(["type", "titulos"], ascending=[True, False])
    return conteo.groupby("type").head(cantidad).reset_index(drop=True)


def duracion_por_decada(df: pd.DataFrame, minimo: int = 50) -> pd.DataFrame:
    """Pregunta 4: duración de las películas según la década de estreno."""
    peliculas = df[df["type"] == PELICULA]
    decada = (peliculas["release_year"] // 10 * 10).rename("decada")
    # Cuartiles en vez de promedio: los especiales cortos y las películas muy
    # largas arrastrarían la media.
    tabla = peliculas.groupby(decada).agg(
        peliculas=("minutos", "count"),
        q1=("minutos", lambda s: s.quantile(0.25)),
        mediana=("minutos", "median"),
        q3=("minutos", lambda s: s.quantile(0.75)),
    )
    # Con una docena de películas, la mediana no representa a la década.
    return tabla[tabla["peliculas"] >= minimo]


def demora_por_anio(df: pd.DataFrame, minimo: int = 50) -> pd.DataFrame:
    """Pregunta 5: años entre el estreno de una película y su llegada a Netflix."""
    # El corte va antes de filtrar: si el año está completo lo dice el catálogo entero.
    datos = _solo_anios_completos(df.dropna(subset=["anio_agregado"]))
    # Solo películas: en las series release_year es el de la última temporada,
    # así que la diferencia no mide cuánto tardaron en llegar.
    datos = datos[datos["type"] == PELICULA]
    datos = datos.assign(demora=datos["anio_agregado"] - datos["release_year"])
    # Una demora negativa es un error de carga: nada llega antes de estrenarse.
    datos = datos[datos["demora"] >= 0]
    tabla = datos.groupby("anio_agregado").agg(
        peliculas=("demora", "size"),
        mediana=("demora", "median"),
        recientes=("demora", lambda s: (s <= 1).mean() * 100),
        antiguas=("demora", lambda s: (s >= 10).mean() * 100),
    )
    # Con pocas películas, una sola mueve mucho el porcentaje del año.
    return tabla[tabla["peliculas"] >= minimo]


def responder_todas(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Calcula las cinco tablas, identificadas por el nombre de su gráfico."""
    return {
        "1_titulos_por_anio": titulos_por_anio(df),
        "2_paises": paises_con_mas_titulos(df),
        "3_generos": generos_mas_comunes(df),
        "4_duracion": duracion_por_decada(df),
        "5_demora": demora_por_anio(df),
    }
