"""Pruebas del repositorio con una base en memoria."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from notas import repositorio
from notas.db import conectar, crear_esquema
from notas.repositorio import NotaNoEncontrada


@pytest.fixture
def conexion() -> Iterator[sqlite3.Connection]:
    """Da a cada prueba una base nueva y vacía."""
    with closing(conectar(":memory:")) as conexion:
        yield conexion


def contar_etiquetas(conexion: sqlite3.Connection) -> int:
    """Cuenta las filas reales de la tabla etiquetas."""
    return conexion.execute("SELECT COUNT(*) FROM etiquetas").fetchone()[0]


def test_agregar_y_listar(conexion):
    primera = repositorio.agregar(conexion, "  Comprar pan ", ["urgente", "Casa"])
    segunda = repositorio.agregar(conexion, "Estudiar SQL")

    notas = repositorio.listar(conexion)

    assert [(n.id, n.texto, n.etiquetas) for n in notas] == [
        (primera, "Comprar pan", ["casa", "urgente"]),
        (segunda, "Estudiar SQL", []),
    ]


def test_listar_sin_notas(conexion):
    assert repositorio.listar(conexion) == []


@pytest.mark.parametrize(("texto", "etiquetas"), [("  ", []), ("Nota", ["ok", " "])])
def test_agregar_vacios_no_guarda_nada(conexion, texto, etiquetas):
    with pytest.raises(ValueError):
        repositorio.agregar(conexion, texto, etiquetas)
    assert repositorio.listar(conexion) == []


def test_inyeccion_sql_se_trata_como_texto(conexion):
    malicioso = "'; DROP TABLE notas; --"

    nota_id = repositorio.agregar(conexion, malicioso, [malicioso])

    assert repositorio.listar(conexion)[0].texto == malicioso
    assert [n.id for n in repositorio.buscar(conexion, malicioso)] == [nota_id]
    assert [n.id for n in repositorio.buscar(conexion, etiqueta=malicioso)] == [nota_id]


def test_buscar_por_texto_y_etiqueta(conexion):
    pan = repositorio.agregar(conexion, "Comprar pan", ["casa", "urgente"])
    leche = repositorio.agregar(conexion, "Comprar leche", ["casa"])
    libro = repositorio.agregar(conexion, "Comprar libro", ["facultad"])

    def ids(**filtros: str) -> list[int]:
        return [nota.id for nota in repositorio.buscar(conexion, **filtros)]

    assert ids(texto="COMPRAR") == [pan, leche, libro]
    assert ids(etiqueta="Casa") == [pan, leche]
    assert ids(texto="pan", etiqueta="casa") == [pan]
    assert ids(texto="libro", etiqueta="casa") == []


def test_buscar_por_etiqueta_muestra_todas_las_etiquetas(conexion):
    repositorio.agregar(conexion, "Comprar pan", ["casa", "urgente"])
    [nota] = repositorio.buscar(conexion, etiqueta="casa")
    assert nota.etiquetas == ["casa", "urgente"]


@pytest.mark.parametrize("comodin", ["%", "_", "\\"])
def test_buscar_comodines_como_texto_literal(conexion, comodin):
    repositorio.agregar(conexion, "sin nada especial")
    esperada = repositorio.agregar(conexion, f"con {comodin} adentro")
    assert [n.id for n in repositorio.buscar(conexion, comodin)] == [esperada]


def test_etiquetar_ignora_repetidas(conexion):
    nota_id = repositorio.agregar(conexion, "Nota", ["casa"])
    repositorio.etiquetar(conexion, nota_id, ["CASA", "nueva", "nueva"])
    assert repositorio.listar(conexion)[0].etiquetas == ["casa", "nueva"]


def test_eliminar_borra_solo_sus_etiquetas(conexion):
    borrada = repositorio.agregar(conexion, "Una", ["casa", "urgente"])
    otra = repositorio.agregar(conexion, "Otra", ["casa"])

    repositorio.eliminar(conexion, borrada)

    assert [n.id for n in repositorio.listar(conexion)] == [otra]
    # Se mira la tabla: listar no mostraría etiquetas huérfanas.
    assert contar_etiquetas(conexion) == 1


def test_id_inexistente(conexion):
    with pytest.raises(NotaNoEncontrada):
        repositorio.eliminar(conexion, 99)
    with pytest.raises(NotaNoEncontrada):
        repositorio.etiquetar(conexion, 99, ["casa"])


def test_crear_esquema_dos_veces_conserva_los_datos(conexion):
    repositorio.agregar(conexion, "Sigo acá", ["casa"])
    crear_esquema(conexion)
    assert len(repositorio.listar(conexion)) == 1


def test_los_datos_persisten_al_reabrir(tmp_path):
    ruta = tmp_path / "prueba.db"
    with closing(conectar(ruta)) as conexion:
        repositorio.agregar(conexion, "Persistente", ["casa"])
    with closing(conectar(ruta)) as conexion:
        assert repositorio.listar(conexion)[0].texto == "Persistente"
