"""Pruebas de la carga del mapa, las búsquedas, el dibujo y la consola."""

import random
from pathlib import Path

import pytest

from laberinto.astar import buscar_astar
from laberinto.bfs import buscar_bfs
from laberinto.dibujo import dibujar
from laberinto.mapa import ErrorMapa, Mapa, Resultado
from main import main

LABERINTOS = Path(__file__).parent.parent / "laberintos"
ALGORITMOS = [buscar_bfs, buscar_astar]


@pytest.fixture
def simple() -> Mapa:
    return Mapa.desde_archivo(LABERINTOS / "simple.txt")


def mapa_aleatorio(semilla: int, lado: int = 12) -> Mapa:
    """Genera un mapa reproducible; puede no tener salida."""
    azar = random.Random(semilla)
    matriz = [
        ["#" if azar.random() < 0.3 else " " for _ in range(lado)]
        for _ in range(lado)
    ]
    inicio, fin = azar.sample(range(lado * lado), 2)
    matriz[inicio // lado][inicio % lado] = "S"
    matriz[fin // lado][fin % lado] = "E"
    return Mapa("\n".join("".join(fila) for fila in matriz))


def verificar_camino(mapa: Mapa, resultado: Resultado) -> None:
    """Comprueba que el camino se pueda recorrer de verdad."""
    camino = resultado.camino
    assert camino is not None
    assert camino[0] == mapa.inicio
    assert camino[-1] == mapa.fin
    assert all(mapa.es_transitable(celda) for celda in camino)
    for (f1, c1), (f2, c2) in zip(camino, camino[1:]):
        assert abs(f1 - f2) + abs(c1 - c2) == 1


# --- Criterios de aceptación ---


def test_misma_longitud_en_el_ejemplo(simple: Mapa) -> None:
    bfs, astar = buscar_bfs(simple), buscar_astar(simple)
    verificar_camino(simple, bfs)
    verificar_camino(simple, astar)
    assert bfs.longitud == astar.longitud


def test_astar_no_explora_mas_que_bfs_en_el_ejemplo(simple: Mapa) -> None:
    assert buscar_astar(simple).explorados <= buscar_bfs(simple).explorados


def test_sin_salida_informa_que_no_hay_camino(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main([str(LABERINTOS / "sin_salida.txt")]) == 0
    assert "no hay camino" in capsys.readouterr().out


# --- Búsquedas ---


@pytest.mark.parametrize("buscar", ALGORITMOS)
def test_elige_la_ruta_corta(buscar) -> None:
    # Se puede ir directo (4 pasos) o rodeando por abajo (8 pasos).
    resultado = buscar(Mapa("S   E\n ### \n     "))
    assert resultado.longitud == 4


@pytest.mark.parametrize("buscar", ALGORITMOS)
def test_sin_camino_cuenta_lo_alcanzable(buscar) -> None:
    resultado = buscar(Mapa("S #E"))
    assert resultado == Resultado(None, 2)
    assert resultado.longitud is None


@pytest.mark.parametrize("buscar", ALGORITMOS)
def test_inicio_y_fin_contiguos(buscar) -> None:
    assert buscar(Mapa("SE")) == Resultado([(0, 0), (0, 1)], 2)


def test_coinciden_en_mapas_aleatorios() -> None:
    con_salida = 0
    for semilla in range(200):
        mapa = mapa_aleatorio(semilla)
        bfs, astar = buscar_bfs(mapa), buscar_astar(mapa)
        assert bfs.longitud == astar.longitud, f"semilla {semilla}"
        if bfs.camino is not None:
            con_salida += 1
            verificar_camino(mapa, bfs)
            verificar_camino(mapa, astar)
    # Evita que la prueba pase sin haber comparado ambos casos.
    assert 0 < con_salida < 200


# --- Mapa ---


def test_vecinos_no_dan_la_vuelta_por_los_bordes() -> None:
    mapa = Mapa("S  \n   \n  E")
    assert set(mapa.vecinos((0, 0))) == {(0, 1), (1, 0)}


def test_filas_cortas_se_completan_con_pared() -> None:
    assert Mapa("S E  \n #").filas == ["S E  ", " ####"]


@pytest.mark.parametrize(
    "texto, mensaje",
    [
        ("", "'S'"),
        ("  E", "'S'"),
        ("S  ", "'E'"),
        ("SS E", "hay 2"),
        ("S x E", "línea 1, columna 3"),
    ],
)
def test_mapas_invalidos(texto: str, mensaje: str) -> None:
    with pytest.raises(ErrorMapa, match=mensaje):
        Mapa(texto)


# --- Dibujo y consola ---


def test_dibujar_marca_el_camino_sin_tapar_los_extremos() -> None:
    mapa = Mapa("S  E\n####")
    assert dibujar(mapa, buscar_bfs(mapa).camino) == "S··E\n####"
    assert dibujar(mapa) == "S  E\n####"


def test_main_muestra_ruta_y_comparacion(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 0
    salida = capsys.readouterr().out
    assert "·" in salida
    assert "BFS" in salida and "A*" in salida
    assert "Longitud" in salida and "Explorados" in salida


def test_main_errores_de_archivo(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([str(tmp_path / "no_existe.txt")]) == 1
    assert "No se pudo leer" in capsys.readouterr().err
    malo = tmp_path / "malo.txt"
    malo.write_text("S  ", encoding="utf-8")
    assert main([str(malo)]) == 1
    assert "Laberinto inválido" in capsys.readouterr().err
