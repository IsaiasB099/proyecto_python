"""Planificación y ejecución de los movimientos de archivos."""

import logging
import os
import shutil
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path

from organizador.reglas import carpeta_para

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Movimiento:
    """Un archivo y el lugar al que debe ir."""

    origen: Path
    destino: Path


def planificar(
    carpeta: Path, reglas: dict[str, str], excluidos: Collection[Path] = ()
) -> list[Movimiento]:
    """Calcula los movimientos necesarios sin tocar el disco."""
    plan: list[Movimiento] = []
    reservados: set[Path] = set()
    for archivo in sorted(carpeta.iterdir()):
        if not _es_organizable(archivo) or archivo in excluidos:
            continue
        deseado = carpeta / carpeta_para(archivo, reglas) / archivo.name
        destino = _destino_libre(deseado, reservados)
        reservados.add(destino)
        plan.append(Movimiento(archivo, destino))
    return plan


def ejecutar(plan: list[Movimiento]) -> tuple[list[Movimiento], list[Movimiento]]:
    """Realiza los movimientos. Devuelve los hechos y los fallidos."""
    hechos: list[Movimiento] = []
    fallidos: list[Movimiento] = []
    for movimiento in plan:
        try:
            _mover(movimiento)
        except OSError as error:
            # Un archivo con problemas no debe frenar a los demás.
            logger.error("No se pudo mover %r: %s", str(movimiento.origen), error)
            fallidos.append(movimiento)
        else:
            logger.info(
                "Movido %r -> %r", str(movimiento.origen), str(movimiento.destino)
            )
            hechos.append(movimiento)
    return hechos, fallidos


def _es_organizable(archivo: Path) -> bool:
    """Indica si es un archivo común, visible y que no es un enlace."""
    # Los ocultos suelen ser configuración, y mover un enlace relativo lo rompe.
    return (
        not archivo.name.startswith(".")
        and not archivo.is_symlink()
        and archivo.is_file()
    )


def _destino_libre(deseado: Path, reservados: set[Path]) -> Path:
    """Agrega _1, _2, etc. hasta dar con un nombre que no esté en uso."""
    # `reservados` cubre los destinos ya planificados que aún no existen en
    # disco: por ejemplo, si a.jpg pasa a a_1.jpg y también hay un a_1.jpg.
    candidato = deseado
    numero = 1
    while candidato in reservados or os.path.lexists(candidato):
        candidato = deseado.with_name(f"{deseado.stem}_{numero}{deseado.suffix}")
        numero += 1
    return candidato


def _mover(movimiento: Movimiento) -> None:
    """Mueve un archivo, creando la carpeta de destino si falta."""
    movimiento.destino.parent.mkdir(exist_ok=True)
    # shutil.move puede pisar el destino, y alguien pudo crearlo después de
    # planificar.
    if os.path.lexists(movimiento.destino):
        raise FileExistsError(f"ya existe {str(movimiento.destino)!r}")
    shutil.move(movimiento.origen, movimiento.destino)
