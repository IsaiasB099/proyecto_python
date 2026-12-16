"""Pruebas del guardado de sesiones."""

from datetime import datetime
from pathlib import Path

from pomodoro.registro import guardar_sesion


def test_crea_el_archivo_y_agrega_sin_repetir_encabezado(tmp_path: Path) -> None:
    ruta = tmp_path / "data" / "sesiones.csv"
    guardar_sesion(
        ruta, datetime(2026, 1, 5, 9, 0), datetime(2026, 1, 5, 9, 25), 25
    )
    guardar_sesion(
        ruta, datetime(2026, 1, 5, 9, 30), datetime(2026, 1, 5, 9, 57, 3), 25
    )
    assert ruta.read_text(encoding="utf-8").splitlines() == [
        "inicio,fin,minutos",
        "2026-01-05 09:00:00,2026-01-05 09:25:00,25",
        "2026-01-05 09:30:00,2026-01-05 09:57:03,25",
    ]
