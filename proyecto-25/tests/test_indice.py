"""Pruebas de indexación, persistencia y línea de comandos."""

import json
import random
import time
from pathlib import Path

import pytest

from buscador.cli import main
from buscador.indice import (
    ErrorIndice,
    cargar_indice,
    construir_indice,
    guardar_indice,
    indexar_carpeta,
)
from buscador.ranking import buscar

CORPUS = Path(__file__).parent.parent / "corpus"


def test_indice_invertido() -> None:
    indice = construir_indice([("a", "gato gato perro"), ("b", "perro")])
    assert indice.documentos == ["a", "b"]
    assert indice.postings == {"gato": {0: 2}, "perro": {0: 1, 1: 1}}


def test_indexa_solo_txt_e_incluye_subcarpetas(tmp_path: Path) -> None:
    (tmp_path / "sub").mkdir()
    (tmp_path / "uno.txt").write_text("gato", encoding="utf-8")
    (tmp_path / "sub" / "dos.txt").write_text("perro", encoding="utf-8")
    (tmp_path / "notas.md").write_text("pez", encoding="utf-8")
    indice = indexar_carpeta(tmp_path)
    assert indice.documentos == ["sub/dos.txt", "uno.txt"]
    assert "pez" not in indice.postings


def test_lee_latin1_y_tolera_documentos_vacios(tmp_path: Path) -> None:
    (tmp_path / "viejo.txt").write_bytes("año".encode("latin-1"))
    (tmp_path / "vacio.txt").touch()
    indice = indexar_carpeta(tmp_path)
    assert [r.documento for r in buscar(indice, ["año"])] == ["viejo.txt"]


def test_carpeta_inexistente_o_sin_txt(tmp_path: Path) -> None:
    with pytest.raises(ErrorIndice, match="No existe"):
        indexar_carpeta(tmp_path / "nada")
    with pytest.raises(ErrorIndice, match="No hay archivos"):
        indexar_carpeta(tmp_path)


def test_recargar_da_los_mismos_resultados(tmp_path: Path) -> None:
    original = indexar_carpeta(CORPUS)
    ruta = tmp_path / "indice.json"
    guardar_indice(original, ruta)
    recargado = cargar_indice(ruta)
    assert recargado == original
    for consulta in (["energia", "sol"], ["agua"], ["tierra", "ceniza"]):
        # Igualdad exacta, sin approx: JSON conserva los flotantes completos.
        assert buscar(recargado, consulta) == buscar(original, consulta) != []


@pytest.mark.parametrize(
    "contenido",
    [
        "{roto",
        "[]",
        json.dumps({"version": 999}),
        json.dumps({"version": 1}),
        json.dumps(
            {"version": 1, "documentos": ["a"], "normas": [1], "postings": {"x": [[7, 1]]}}
        ),
    ],
)
def test_indice_invalido(tmp_path: Path, contenido: str) -> None:
    ruta = tmp_path / "indice.json"
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ErrorIndice):
        cargar_indice(ruta)


def test_indexa_500_documentos_en_tiempo_razonable(tmp_path: Path) -> None:
    azar = random.Random(25)
    vocabulario = [f"palabra{n}" for n in range(5000)]
    for numero in range(500):
        texto = " ".join(azar.choices(vocabulario, k=300))
        (tmp_path / f"{numero:03}.txt").write_text(texto, encoding="utf-8")
    inicio = time.perf_counter()
    indice = indexar_carpeta(tmp_path)
    assert time.perf_counter() - inicio < 5
    assert len(indice.documentos) == 500


def test_cli_indexar_y_buscar(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ruta = str(tmp_path / "indice.json")
    assert main(["indexar", str(CORPUS), "--indice", ruta]) == 0
    assert "12 documentos" in capsys.readouterr().out
    # Sin tilde a propósito: tiene que encontrar "canción".
    assert main(["buscar", "cancion", "-k", "1", "--indice", ruta]) == 0
    assert capsys.readouterr().out.startswith("1. guitarra.txt")
    assert main(["buscar", "dragones", "--indice", ruta]) == 0
    assert "Sin resultados" in capsys.readouterr().out
    assert main(["buscar", "de la", "--indice", ruta]) == 0
    assert "términos útiles" in capsys.readouterr().out


def test_cli_errores(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["buscar", "sol", "--indice", str(tmp_path / "no.json")]) == 1
    assert "No existe el índice" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        main(["buscar", "sol", "-k", "0"])
