"""Pruebas de la máquina de estados, con un reloj falso y sin ventanas."""

import pytest

from pomodoro.logica import Configuracion, Estado, Fase, Temporizador, formatear


class RelojFalso:
    """Reloj que solo avanza cuando la prueba lo pide."""

    def __init__(self) -> None:
        self.ahora = 1000.0

    def __call__(self) -> float:
        return self.ahora


@pytest.fixture
def reloj() -> RelojFalso:
    return RelojFalso()


@pytest.fixture
def temporizador(reloj: RelojFalso) -> Temporizador:
    return Temporizador(reloj=reloj)


def terminar_fase(temporizador: Temporizador, reloj: RelojFalso) -> Fase | None:
    """Adelanta el reloj hasta el final de la fase actual."""
    reloj.ahora += temporizador.restante
    return temporizador.actualizar()


def test_estado_inicial(temporizador: Temporizador) -> None:
    assert temporizador.estado is Estado.DETENIDO
    assert temporizador.fase is Fase.TRABAJO
    assert temporizador.restante == 25 * 60


def test_detenido_no_descuenta(temporizador: Temporizador, reloj: RelojFalso) -> None:
    reloj.ahora += 9999
    assert temporizador.actualizar() is None
    assert temporizador.restante == 25 * 60


def test_corriendo_descuenta(temporizador: Temporizador, reloj: RelojFalso) -> None:
    temporizador.iniciar()
    reloj.ahora += 90
    assert temporizador.actualizar() is None
    assert temporizador.restante == 25 * 60 - 90


def test_pausar_y_reanudar_conserva_el_restante(
    temporizador: Temporizador, reloj: RelojFalso
) -> None:
    temporizador.iniciar()
    reloj.ahora += 100
    temporizador.pausar()
    reloj.ahora += 5000
    assert temporizador.actualizar() is None
    assert temporizador.restante == 1400
    temporizador.iniciar()
    assert temporizador.restante == 1400
    reloj.ahora += 10
    assert temporizador.restante == 1390


def test_iniciar_dos_veces_no_reinicia_la_cuenta(
    temporizador: Temporizador, reloj: RelojFalso
) -> None:
    temporizador.iniciar()
    reloj.ahora += 60
    temporizador.iniciar()
    assert temporizador.restante == 24 * 60


def test_pausar_detenido_no_hace_nada(temporizador: Temporizador) -> None:
    temporizador.pausar()
    assert temporizador.estado is Estado.DETENIDO


def test_cambia_de_fase_y_sigue_corriendo(
    temporizador: Temporizador, reloj: RelojFalso
) -> None:
    temporizador.iniciar()
    assert terminar_fase(temporizador, reloj) is Fase.TRABAJO
    assert temporizador.fase is Fase.DESCANSO_CORTO
    assert temporizador.restante == 5 * 60
    assert temporizador.estado is Estado.CORRIENDO
    assert terminar_fase(temporizador, reloj) is Fase.DESCANSO_CORTO
    assert temporizador.fase is Fase.TRABAJO


def test_descanso_largo_cada_cuatro_ciclos(
    temporizador: Temporizador, reloj: RelojFalso
) -> None:
    temporizador.iniciar()
    descansos = []
    for _ in range(8):
        terminar_fase(temporizador, reloj)
        descansos.append(temporizador.fase)
        terminar_fase(temporizador, reloj)
    assert descansos == ([Fase.DESCANSO_CORTO] * 3 + [Fase.DESCANSO_LARGO]) * 2
    assert temporizador.ciclos == 8


def test_un_atraso_largo_avanza_una_sola_fase(
    temporizador: Temporizador, reloj: RelojFalso
) -> None:
    temporizador.iniciar()
    reloj.ahora += 10 * 3600
    assert temporizador.actualizar() is Fase.TRABAJO
    assert temporizador.restante == 5 * 60
    assert temporizador.actualizar() is None


def test_reiniciar_vuelve_al_principio(
    temporizador: Temporizador, reloj: RelojFalso
) -> None:
    temporizador.iniciar()
    terminar_fase(temporizador, reloj)
    temporizador.reiniciar()
    assert temporizador.estado is Estado.DETENIDO
    assert temporizador.fase is Fase.TRABAJO
    assert temporizador.ciclos == 0
    assert temporizador.restante == 25 * 60


def test_configurar_cambia_las_duraciones(
    temporizador: Temporizador, reloj: RelojFalso
) -> None:
    temporizador.configurar(Configuracion(50, 10, 30))
    assert temporizador.restante == 50 * 60
    temporizador.iniciar()
    terminar_fase(temporizador, reloj)
    assert temporizador.restante == 10 * 60


def test_no_se_configura_en_marcha(temporizador: Temporizador) -> None:
    temporizador.iniciar()
    with pytest.raises(RuntimeError):
        temporizador.configurar(Configuracion(1, 1, 1))


@pytest.mark.parametrize("minutos", [(0, 5, 15), (25, -1, 15), (25, 5, 0)])
def test_configuracion_invalida(minutos: tuple[int, int, int]) -> None:
    with pytest.raises(ValueError):
        Configuracion(*minutos)


@pytest.mark.parametrize(
    ("segundos", "esperado"),
    [(1500, "25:00"), (59.2, "01:00"), (0.1, "00:01"), (0, "00:00"), (7200, "120:00")],
)
def test_formatear(segundos: float, esperado: str) -> None:
    assert formatear(segundos) == esperado
