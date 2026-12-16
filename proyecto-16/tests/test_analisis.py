"""Pruebas de las cinco preguntas, con resultados calculados a mano."""

import pytest

from src import analisis
from src.analisis import PELICULA, SERIE


def test_titulos_por_anio_descarta_el_ultimo_anio_incompleto(limpio):
    tabla = analisis.titulos_por_anio(limpio)
    # 2020 solo llega hasta enero, así que no aparece.
    assert list(tabla.index) == [2018, 2019]
    assert tabla.loc[2018].to_dict() == {PELICULA: 1, SERIE: 0}
    assert tabla.loc[2019].to_dict() == {PELICULA: 2, SERIE: 1}


def test_paises_cuenta_coproducciones_e_ignora_vacios(limpio):
    tabla = analisis.paises_con_mas_titulos(limpio)
    assert list(tabla.index) == ["Paraguay", "Brazil"]
    assert tabla.loc["Paraguay"].to_dict() == {PELICULA: 3, SERIE: 1}
    assert tabla.loc["Brazil"].to_dict() == {PELICULA: 1, SERIE: 1}


def test_generos_usa_el_porcentaje_de_cada_tipo(limpio):
    tabla = analisis.generos_mas_comunes(limpio).set_index("listed_in")
    assert tabla.loc["Dramas", "porcentaje"] == 100
    assert tabla.loc["Comedies", "porcentaje"] == 25
    assert tabla.loc["TV Dramas", "titulos"] == 2


def test_generos_respeta_la_cantidad_por_tipo(limpio):
    tabla = analisis.generos_mas_comunes(limpio, cantidad=1)
    assert list(tabla["listed_in"]) == ["Dramas", "TV Dramas"]


def test_duracion_agrupa_por_decada_sin_series(limpio):
    tabla = analisis.duracion_por_decada(limpio, minimo=1)
    assert tabla["peliculas"].to_dict() == {2000: 2, 2010: 1, 2020: 1}
    assert tabla.loc[2000, "mediana"] == 105


def test_duracion_descarta_decadas_con_pocas_peliculas(limpio):
    assert list(analisis.duracion_por_decada(limpio, minimo=2).index) == [2000]


def test_demora_ignora_series_y_valores_negativos(limpio):
    tabla = analisis.demora_por_anio(limpio, minimo=1)
    assert tabla.loc[2018, "mediana"] == 18
    assert tabla.loc[2018, "antiguas"] == 100
    # En 2019 queda solo s1: s5 se "estrenó" después de llegar y s6 es una serie.
    assert tabla.loc[2019, "peliculas"] == 1
    assert tabla.loc[2019, "recientes"] == pytest.approx(100)
