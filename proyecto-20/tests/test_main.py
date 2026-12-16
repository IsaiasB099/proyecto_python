"""Pruebas del programa completo: de los CSV al .xlsx."""

from pathlib import Path

import pytest
from openpyxl import load_workbook

from main import main

ENCABEZADO = "fecha,producto,cantidad,precio_unitario\n"


@pytest.fixture
def proyecto(tmp_path: Path) -> Path:
    """Carpeta temporal con configuración y dos CSV."""
    (tmp_path / "config.toml").write_text(
        '[rutas]\nentrada = "entrada"\nsalida = "salida/informe.xlsx"\n'
        "[formato]\nmoneda = '\"₲\" #,##0'\ncolor_encabezado = \"1F4E78\"\n",
        encoding="utf-8",
    )
    entrada = tmp_path / "entrada"
    entrada.mkdir()
    (entrada / "enero.csv").write_text(
        ENCABEZADO + "2026-01-05,Mouse,2,1000\n2026-01-06,Monitor,1,5000\n",
        encoding="utf-8",
    )
    # Con BOM, como los CSV que exporta Excel.
    (entrada / "febrero.csv").write_text(
        ENCABEZADO + "07/02/2026,=1+1,3,1000\n07/02/2026,Mouse,,1000\n",
        encoding="utf-8-sig",
    )
    return tmp_path


def ejecutar(proyecto: Path) -> int:
    return main(["--config", str(proyecto / "config.toml")])


def test_genera_informe_completo(
    proyecto: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert ejecutar(proyecto) == 0
    assert "Ventas válidas: 3 | filas descartadas: 1" in capsys.readouterr().out

    libro = load_workbook(proyecto / "salida" / "informe.xlsx")
    assert libro.sheetnames == ["Datos", "Resumen por producto", "Resumen mensual"]

    datos, producto, mensual = libro.worksheets
    assert sum(celda.value for celda in datos["E"][1:]) == 10000
    for hoja in (producto, mensual):
        assert [celda.value for celda in hoja[hoja.max_row]] == ["TOTAL", 6, 10000]
        assert len(hoja._charts) == 1
    assert list(mensual.values)[1:3] == [("2026-01", 3, 7000), ("2026-02", 3, 3000)]


def test_formato(proyecto: Path) -> None:
    ejecutar(proyecto)
    datos = load_workbook(proyecto / "salida" / "informe.xlsx")["Datos"]
    assert datos["A1"].font.bold
    assert datos["A1"].fill.fgColor.rgb.endswith("1F4E78")
    assert datos["A2"].number_format == "dd/mm/yyyy"
    assert datos["E2"].number_format == '"₲" #,##0'
    assert datos["B4"].value == "=1+1"
    assert datos["B4"].data_type == "s"


def test_columnas_faltantes(
    proyecto: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (proyecto / "entrada" / "malo.csv").write_text(
        "fecha,producto\n2026-01-01,Mouse\n", encoding="utf-8"
    )
    assert ejecutar(proyecto) == 1
    error = capsys.readouterr().err
    assert "malo.csv: faltan columnas: cantidad, precio_unitario" in error
    assert not (proyecto / "salida").exists()


def test_carpeta_sin_csv(proyecto: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for ruta in (proyecto / "entrada").iterdir():
        ruta.unlink()
    assert ejecutar(proyecto) == 1
    assert "no hay archivos CSV" in capsys.readouterr().err


def test_config_incompleta(proyecto: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (proyecto / "config.toml").write_text('[rutas]\nentrada = "x"\n', encoding="utf-8")
    assert ejecutar(proyecto) == 1
    assert "falta el texto 'color_encabezado' en [formato]" in capsys.readouterr().err
