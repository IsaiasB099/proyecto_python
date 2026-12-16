"""Pruebas de la limpieza."""

import pandas as pd
import pytest

from src.limpieza import SIN_DATO, cargar, convertir_fechas, limpiar


def por_id(df: pd.DataFrame, show_id: str) -> pd.Series:
    return df.set_index("show_id").loc[show_id]


def test_quita_el_duplicado_aunque_difiera_en_id_y_espacios(limpio):
    assert list(limpio["show_id"]) == ["s1", "s3", "s4", "s5", "s6", "s7"]


def test_conserva_versiones_dobladas(crudo):
    doblada = crudo.iloc[[0]].assign(show_id="s8", title="Repetida (Hindi)")
    resultado = limpiar(pd.concat([crudo, doblada], ignore_index=True))
    assert "s8" in set(resultado["show_id"])


def test_convierte_fechas_con_espacios(limpio):
    assert por_id(limpio, "s3")["date_added"] == pd.Timestamp(2018, 6, 2)
    assert por_id(limpio, "s3")["anio_agregado"] == 2018


def test_fecha_faltante_queda_nula(limpio):
    assert pd.isna(por_id(limpio, "s4")["date_added"])
    assert pd.isna(por_id(limpio, "s4")["anio_agregado"])


def test_fecha_con_formato_inesperado_avisa(crudo):
    with pytest.raises(ValueError):
        convertir_fechas(crudo.assign(date_added="2019-05-01"))


def test_separa_minutos_y_temporadas(limpio):
    assert por_id(limpio, "s3")["minutos"] == 120
    assert pd.isna(por_id(limpio, "s3")["temporadas"])
    assert por_id(limpio, "s6")["temporadas"] == 1
    assert por_id(limpio, "s7")["temporadas"] == 3
    assert pd.isna(por_id(limpio, "s7")["minutos"])


def test_marca_los_textos_faltantes(limpio):
    assert por_id(limpio, "s4")["director"] == SIN_DATO
    assert por_id(limpio, "s4")["country"] == SIN_DATO


def test_no_modifica_la_tabla_recibida(crudo):
    copia = crudo.copy(deep=True)
    limpiar(crudo)
    pd.testing.assert_frame_equal(crudo, copia)


def test_cargar_solo_toma_como_nula_la_celda_vacia(tmp_path):
    ruta = tmp_path / "datos.csv"
    ruta.write_text("title,director\nNA,\n", encoding="utf-8")
    datos = cargar(ruta)
    assert datos.loc[0, "title"] == "NA"
    assert pd.isna(datos.loc[0, "director"])
