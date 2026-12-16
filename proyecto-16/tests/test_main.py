"""Prueba de punta a punta con el dataset real."""

import main

FIRMA_PNG = b"\x89PNG\r\n\x1a\n"


def test_genera_todo_sin_alterar_el_original(tmp_path, monkeypatch, capsys):
    # Las salidas van a una carpeta temporal para no pisar las del proyecto.
    monkeypatch.setattr(main, "RAIZ", tmp_path)
    monkeypatch.setattr(main, "CSV_LIMPIO", tmp_path / "procesado" / "limpio.csv")
    monkeypatch.setattr(main, "FIGURAS", tmp_path / "figuras")
    antes = main.CSV_ORIGINAL.read_bytes()

    assert main.main() == 0

    assert main.CSV_ORIGINAL.read_bytes() == antes
    assert main.CSV_LIMPIO.exists()
    figuras = sorted(main.FIGURAS.glob("*.png"))
    assert len(figuras) == 5
    assert all(figura.read_bytes().startswith(FIRMA_PNG) for figura in figuras)
    assert "7786" in capsys.readouterr().out


def test_avisa_si_falta_el_dataset(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(main, "CSV_ORIGINAL", tmp_path / "no_existe.csv")
    assert main.main() == 1
    assert "No se encontró" in capsys.readouterr().err
