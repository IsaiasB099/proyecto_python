"""Pruebas de los conteos y del programa completo."""

from datetime import datetime
from pathlib import Path

import pytest

from estadisticas import calcular
from logs import main
from parser import Registro

EJEMPLO = Path(__file__).resolve().parent.parent / "ejemplo.log"


def crear(
    ip: str = "192.0.2.1", estado: int = 200, fecha: datetime = datetime(2026, 12, 16)
) -> Registro:
    """Crea un registro con valores por defecto."""
    return Registro(ip=ip, fecha=fecha, metodo="GET", ruta="/", estado=estado)


def test_cuenta_validas_omitidas_y_estados() -> None:
    resultado = calcular([crear(), None, crear(estado=404), crear(), None])
    assert (resultado.validas, resultado.omitidas) == (3, 2)
    assert resultado.por_estado == {200: 2, 404: 1}


def test_top_ips_ordena_limita_y_desempata_por_aparicion() -> None:
    resultado = calcular(crear(ip=ip) for ip in ["c", "a", "b", "b", "d"])
    assert resultado.top_ips(3) == [("b", 2), ("c", 1), ("a", 1)]
    assert len(resultado.top_ips(100)) == 4


def test_errores_por_hora_separa_dias_e_ignora_no_errores() -> None:
    resultado = calcular(
        [
            crear(estado=404, fecha=datetime(2026, 12, 15, 14, 1)),
            crear(estado=400, fecha=datetime(2026, 12, 16, 14, 0)),
            crear(estado=500, fecha=datetime(2026, 12, 16, 14, 59, 59)),
            crear(estado=399, fecha=datetime(2026, 12, 16, 14, 30)),
        ]
    )
    assert resultado.errores_por_hora == {
        datetime(2026, 12, 15, 14): 1,
        datetime(2026, 12, 16, 14): 2,
    }


def test_programa_con_el_ejemplo(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(EJEMPLO), "--top", "1"]) == 0
    salida = capsys.readouterr().out
    assert "Líneas válidas: 12" in salida
    assert "omitidas): 4" in salida
    assert "192.0.2.10" in salida
    assert "203.0.113.5" not in salida
    assert "2026-12-16 14:00" in salida


def test_programa_con_log_vacio(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ruta = tmp_path / "vacio.log"
    ruta.touch()
    assert main([str(ruta)]) == 0
    assert "Líneas válidas: 0" in capsys.readouterr().out


@pytest.mark.parametrize(
    "argumentos",
    [["no-existe.log"], [str(EJEMPLO.parent)], [str(EJEMPLO), "--top", "0"]],
)
def test_argumentos_invalidos_salen_con_2(argumentos: list[str]) -> None:
    with pytest.raises(SystemExit) as salida:
        main(argumentos)
    assert salida.value.code == 2
