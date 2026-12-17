"""Pruebas de la caché con expiración."""

import pytest

from clima.cache import Cache


@pytest.fixture
def cache(tmp_path, reloj):
    return Cache(tmp_path / "cache", ttl=600, ahora=reloj)


def test_sin_dato_devuelve_none(cache):
    assert cache.leer("Asunción") is None


def test_dato_vigente_se_recupera_igual(cache, reloj, clima):
    cache.guardar("Asunción", clima)
    reloj.hora += 599
    entrada = cache.leer("Asunción")
    assert entrada.clima == clima
    assert entrada.vigente
    assert entrada.antiguedad == 599


def test_dato_vencido_se_conserva(cache, reloj, clima):
    cache.guardar("Asunción", clima)
    reloj.hora += 600
    entrada = cache.leer("Asunción")
    assert not entrada.vigente
    assert entrada.clima == clima


def test_reloj_atrasado_no_deja_el_dato_vigente(cache, reloj, clima):
    cache.guardar("Asunción", clima)
    reloj.hora -= 5000
    assert not cache.leer("Asunción").vigente


@pytest.mark.parametrize("contenido", ["{a medias", "[]", "{}", '{"clima": {}}'])
def test_archivo_corrupto_equivale_a_no_tener(cache, tmp_path, clima, contenido):
    cache.guardar("Asunción", clima)
    (archivo,) = (tmp_path / "cache").iterdir()
    archivo.write_text(contenido, encoding="utf-8")
    assert cache.leer("Asunción") is None


def test_mayusculas_y_espacios_no_cambian_la_clave(cache, clima):
    cache.guardar("Asunción", clima)
    assert cache.leer(" ASUNCIÓN ") is not None


def test_nombre_con_barras_no_sale_de_la_carpeta(cache, tmp_path, clima):
    cache.guardar("../fuera", clima)
    assert [p.name for p in tmp_path.iterdir()] == ["cache"]
    assert cache.leer("../fuera") is not None
