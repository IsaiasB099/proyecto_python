"""Pruebas del movimiento de archivos, siempre en carpetas temporales."""

from pathlib import Path

import pytest

from organizador.cli import main
from organizador.mover import ejecutar, planificar

REGLAS = {".jpg": "Imágenes", ".pdf": "Documentos"}


@pytest.fixture
def carpeta(tmp_path: Path) -> Path:
    """Carpeta a ordenar, separada del log para no mezclarlos."""
    ruta = tmp_path / "descargas"
    ruta.mkdir()
    return ruta


def contenido(carpeta: Path) -> dict[str, str]:
    """Devuelve ruta relativa → texto de cada archivo de la carpeta."""
    return {
        ruta.relative_to(carpeta).as_posix(): ruta.read_text()
        for ruta in carpeta.rglob("*")
        if ruta.is_file()
    }


def test_ordena_por_tipo(carpeta: Path) -> None:
    for nombre in ("a.JPG", "b.pdf", "c.xyz"):
        (carpeta / nombre).write_text(nombre)

    hechos, fallidos = ejecutar(planificar(carpeta, REGLAS))

    assert len(hechos) == 3
    assert fallidos == []
    assert contenido(carpeta) == {
        "Imágenes/a.JPG": "a.JPG",
        "Documentos/b.pdf": "b.pdf",
        "Otros/c.xyz": "c.xyz",
    }


def test_dry_run_no_toca_nada(
    carpeta: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (carpeta / "a.jpg").write_text("a")
    log = tmp_path / "prueba.log"

    assert main([str(carpeta), "--dry-run", "--log", str(log)]) == 0

    assert [ruta.name for ruta in carpeta.iterdir()] == ["a.jpg"]
    assert not log.exists()
    assert "a.jpg -> Imágenes/a.jpg" in capsys.readouterr().out


def test_nombres_repetidos_no_se_pisan(carpeta: Path) -> None:
    (carpeta / "Imágenes").mkdir()
    (carpeta / "Imágenes" / "a.jpg").write_text("original")
    (carpeta / "Imágenes" / "a_1.jpg").write_text("primera copia")
    (carpeta / "a.jpg").write_text("nuevo")

    ejecutar(planificar(carpeta, REGLAS))

    assert contenido(carpeta) == {
        "Imágenes/a.jpg": "original",
        "Imágenes/a_1.jpg": "primera copia",
        "Imágenes/a_2.jpg": "nuevo",
    }


def test_sufijo_no_choca_con_otro_del_mismo_plan(carpeta: Path) -> None:
    (carpeta / "Imágenes").mkdir()
    (carpeta / "Imágenes" / "a.jpg").write_text("original")
    (carpeta / "a.jpg").write_text("nuevo")
    (carpeta / "a_1.jpg").write_text("otro")

    _, fallidos = ejecutar(planificar(carpeta, REGLAS))

    assert fallidos == []
    assert sorted(contenido(carpeta).values()) == ["nuevo", "original", "otro"]


def test_no_pisa_un_destino_creado_despues_de_planificar(carpeta: Path) -> None:
    (carpeta / "a.jpg").write_text("nuevo")
    plan = planificar(carpeta, REGLAS)
    (carpeta / "Imágenes").mkdir()
    (carpeta / "Imágenes" / "a.jpg").write_text("intruso")

    hechos, fallidos = ejecutar(plan)

    assert hechos == []
    assert fallidos == plan
    assert contenido(carpeta) == {"a.jpg": "nuevo", "Imágenes/a.jpg": "intruso"}


def test_ignora_ocultos_enlaces_y_subcarpetas(carpeta: Path) -> None:
    (carpeta / ".env").write_text("secreto")
    (carpeta / "proyecto").mkdir()
    (carpeta / "proyecto" / "a.jpg").write_text("a")
    (carpeta / "enlace.jpg").symlink_to(carpeta / "proyecto" / "a.jpg")

    assert planificar(carpeta, REGLAS) == []


def test_segunda_corrida_no_hace_nada(carpeta: Path) -> None:
    (carpeta / "a.jpg").write_text("a")
    ejecutar(planificar(carpeta, REGLAS))
    assert planificar(carpeta, REGLAS) == []


def test_un_fallo_no_frena_al_resto(carpeta: Path, tmp_path: Path) -> None:
    # Va a la carpeta "Otros", pero él mismo impide crearla.
    (carpeta / "Otros").write_text("estorbo")
    (carpeta / "b.pdf").write_text("b")
    (carpeta / "z.jpg").write_text("z")
    log = tmp_path / "prueba.log"

    assert main([str(carpeta), "--log", str(log)]) == 1

    assert contenido(carpeta) == {
        "Otros": "estorbo",
        "Documentos/b.pdf": "b",
        "Imágenes/z.jpg": "z",
    }
    assert "ERROR" in log.read_text(encoding="utf-8")


def test_cada_movimiento_queda_en_el_log(carpeta: Path, tmp_path: Path) -> None:
    (carpeta / "a.jpg").write_text("a")
    (carpeta / "b.pdf").write_text("b")
    log = tmp_path / "prueba.log"

    assert main([str(carpeta), "--log", str(log)]) == 0

    lineas = log.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 2
    assert str(carpeta / "a.jpg") in lineas[0]
    assert str(carpeta / "Imágenes" / "a.jpg") in lineas[0]


def test_el_log_dentro_de_la_carpeta_no_se_mueve(carpeta: Path) -> None:
    log = carpeta / "prueba.log"
    log.write_text("")
    (carpeta / "a.jpg").write_text("a")

    assert main([str(carpeta), "--log", str(log)]) == 0

    assert log.exists()


def test_sin_log_no_se_mueve_nada(carpeta: Path, tmp_path: Path) -> None:
    (carpeta / "a.jpg").write_text("a")
    assert main([str(carpeta), "--log", str(tmp_path / "no" / "x.log")]) == 1
    assert contenido(carpeta) == {"a.jpg": "a"}


def test_carpeta_inexistente(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as salida:
        main([str(tmp_path / "nada")])
    assert salida.value.code == 2
