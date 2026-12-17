"""Rutas de /tareas."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.database import obtener_sesion
from app.models import Tarea
from app.schemas import (
    Error,
    FiltroTareas,
    Pagina,
    TareaActualizar,
    TareaCrear,
    TareaLeer,
)

router = APIRouter(prefix="/tareas", tags=["tareas"])

Sesion = Annotated[Session, Depends(obtener_sesion)]
TareaId = Annotated[int, Path(ge=1, le=2**63 - 1)]

# Solo documenta el error en /docs; el código lo pone app/main.py.
NO_EXISTE: dict[int | str, dict[str, Any]] = {404: {"model": Error}}


@router.get("", response_model=Pagina[TareaLeer])
def listar(sesion: Sesion, filtro: Annotated[FiltroTareas, Query()]) -> Pagina[Any]:
    """Lista tareas con filtros, orden y paginación."""
    return crud.listar_tareas(sesion, filtro)


@router.post(
    "",
    response_model=TareaLeer,
    status_code=status.HTTP_201_CREATED,
    responses=NO_EXISTE,
)
def crear(sesion: Sesion, datos: TareaCrear) -> Tarea:
    """Crea una tarea; las etiquetas nuevas se crean solas."""
    return crud.crear_tarea(sesion, datos)


@router.get("/{tarea_id}", response_model=TareaLeer, responses=NO_EXISTE)
def obtener(sesion: Sesion, tarea_id: TareaId) -> Tarea:
    """Devuelve una tarea."""
    return crud.obtener_tarea(sesion, tarea_id)


@router.patch("/{tarea_id}", response_model=TareaLeer, responses=NO_EXISTE)
def actualizar(sesion: Sesion, tarea_id: TareaId, datos: TareaActualizar) -> Tarea:
    """Cambia los campos enviados de una tarea."""
    return crud.actualizar_tarea(sesion, tarea_id, datos)


@router.delete(
    "/{tarea_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NO_EXISTE
)
def borrar(sesion: Sesion, tarea_id: TareaId) -> None:
    """Borra una tarea."""
    crud.borrar_tarea(sesion, tarea_id)
