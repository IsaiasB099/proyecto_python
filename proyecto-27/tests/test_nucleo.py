"""Pruebas del núcleo con una base en memoria."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest

from notas import nucleo
from notas.nucleo import NotaNoEncontrada, conectar, crear_esquema


@pytest.fixture
def conexion() -> Iterator[sqlite3.Connection]:
    """Da a cada prueba una base nueva y vacía."""
    with closing(conectar(":memory:")) as conexion:
        yield conexion


def contar_etiquetas(conexion: sqlite3.Connection) -> int:
    """Cuenta las filas reales de la tabla etiquetas."""
    return int(conexion.execute("SELECT COUNT(*) FROM etiquetas").fetchone()[0])


def test_agregar_y_listar(conexion: sqlite3.Connection) -> None:
    primera = nucleo.agregar(conexion, "  Comprar pan ", ["urgente", "Casa"])
    segunda = nucleo.agregar(conexion, "Estudiar SQL")

    notas = nucleo.listar(conexion)

    assert [(n.id, n.texto, n.etiquetas) for n in notas] == [
        (primera, "Comprar pan", ["casa", "urgente"]),
        (segunda, "Estudiar SQL", []),
    ]


def test_listar_sin_notas(conexion: sqlite3.Connection) -> None:
    assert nucleo.listar(conexion) == []


@pytest.mark.parametrize(("texto", "etiquetas"), [("  ", []), ("Nota", ["ok", " "])])
def test_agregar_vacios_no_guarda_nada(
    conexion: sqlite3.Connection, texto: str, etiquetas: list[str]
) -> None:
    with pytest.raises(ValueError):
        nucleo.agregar(conexion, texto, etiquetas)
    assert nucleo.listar(conexion) == []


def test_inyeccion_sql_se_trata_como_texto(conexion: sqlite3.Connection) -> None:
    malicioso = "'; DROP TABLE notas; --"

    nota_id = nucleo.agregar(conexion, malicioso, [malicioso])

    assert nucleo.listar(conexion)[0].texto == malicioso
    assert [n.id for n in nucleo.buscar(conexion, malicioso)] == [nota_id]
    assert [n.id for n in nucleo.buscar(conexion, etiqueta=malicioso)] == [nota_id]


def test_buscar_por_texto_y_etiqueta(conexion: sqlite3.Connection) -> None:
    pan = nucleo.agregar(conexion, "Comprar pan", ["casa", "urgente"])
    leche = nucleo.agregar(conexion, "Comprar leche", ["casa"])
    libro = nucleo.agregar(conexion, "Comprar libro", ["facultad"])

    def ids(**filtros: str) -> list[int]:
        return [nota.id for nota in nucleo.buscar(conexion, **filtros)]

    assert ids(texto="COMPRAR") == [pan, leche, libro]
    assert ids(etiqueta="Casa") == [pan, leche]
    assert ids(texto="pan", etiqueta="casa") == [pan]
    assert ids(texto="libro", etiqueta="casa") == []


def test_buscar_por_etiqueta_muestra_todas_las_etiquetas(
    conexion: sqlite3.Connection,
) -> None:
    nucleo.agregar(conexion, "Comprar pan", ["casa", "urgente"])
    [nota] = nucleo.buscar(conexion, etiqueta="casa")
    assert nota.etiquetas == ["casa", "urgente"]


@pytest.mark.parametrize("comodin", ["%", "_", "\\"])
def test_buscar_comodines_como_texto_literal(
    conexion: sqlite3.Connection, comodin: str
) -> None:
    nucleo.agregar(conexion, "sin nada especial")
    esperada = nucleo.agregar(conexion, f"con {comodin} adentro")
    assert [n.id for n in nucleo.buscar(conexion, comodin)] == [esperada]


def test_etiquetar_ignora_repetidas(conexion: sqlite3.Connection) -> None:
    nota_id = nucleo.agregar(conexion, "Nota", ["casa"])
    nucleo.etiquetar(conexion, nota_id, ["CASA", "nueva", "nueva"])
    assert nucleo.listar(conexion)[0].etiquetas == ["casa", "nueva"]


def test_eliminar_borra_solo_sus_etiquetas(conexion: sqlite3.Connection) -> None:
    borrada = nucleo.agregar(conexion, "Una", ["casa", "urgente"])
    otra = nucleo.agregar(conexion, "Otra", ["casa"])

    nucleo.eliminar(conexion, borrada)

    assert [n.id for n in nucleo.listar(conexion)] == [otra]
    # Se mira la tabla: listar no mostraría etiquetas huérfanas.
    assert contar_etiquetas(conexion) == 1


def test_id_inexistente(conexion: sqlite3.Connection) -> None:
    with pytest.raises(NotaNoEncontrada):
        nucleo.eliminar(conexion, 99)
    with pytest.raises(NotaNoEncontrada):
        nucleo.etiquetar(conexion, 99, ["casa"])


def test_crear_esquema_dos_veces_conserva_los_datos(
    conexion: sqlite3.Connection,
) -> None:
    nucleo.agregar(conexion, "Sigo acá", ["casa"])
    crear_esquema(conexion)
    assert len(nucleo.listar(conexion)) == 1


def test_los_datos_persisten_al_reabrir(tmp_path: Path) -> None:
    ruta = tmp_path / "prueba.db"
    with closing(conectar(ruta)) as conexion:
        nucleo.agregar(conexion, "Persistente", ["casa"])
    with closing(conectar(ruta)) as conexion:
        assert nucleo.listar(conexion)[0].texto == "Persistente"
