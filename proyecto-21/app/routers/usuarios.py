"""Rutas de /usuarios."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.database import obtener_sesion
from app.models import Usuario
from app.schemas import (
    Error,
    Pagina,
    Paginacion,
    UsuarioActualizar,
    UsuarioCrear,
    UsuarioLeer,
)

router = APIRouter(prefix="/usuarios", tags=["usuarios"])

Sesion = Annotated[Session, Depends(obtener_sesion)]
UsuarioId = Annotated[int, Path(ge=1, le=2**63 - 1)]

# Solo documentan los errores en /docs; el código lo pone app/main.py.
NO_EXISTE: dict[int | str, dict[str, Any]] = {404: {"model": Error}}
CONFLICTO: dict[int | str, dict[str, Any]] = {409: {"model": Error}}


@router.get("", response_model=Pagina[UsuarioLeer])
def listar(sesion: Sesion, paginacion: Annotated[Paginacion, Query()]) -> Pagina[Any]:
    """Lista los usuarios por páginas."""
    return crud.listar_usuarios(sesion, paginacion)


@router.post(
    "",
    response_model=UsuarioLeer,
    status_code=status.HTTP_201_CREATED,
    responses=CONFLICTO,
)
def crear(sesion: Sesion, datos: UsuarioCrear) -> Usuario:
    """Crea un usuario."""
    return crud.crear_usuario(sesion, datos)


@router.get("/{usuario_id}", response_model=UsuarioLeer, responses=NO_EXISTE)
def obtener(sesion: Sesion, usuario_id: UsuarioId) -> Usuario:
    """Devuelve un usuario."""
    return crud.obtener_usuario(sesion, usuario_id)


@router.patch(
    "/{usuario_id}", response_model=UsuarioLeer, responses=NO_EXISTE | CONFLICTO
)
def actualizar(
    sesion: Sesion, usuario_id: UsuarioId, datos: UsuarioActualizar
) -> Usuario:
    """Cambia los campos enviados de un usuario."""
    return crud.actualizar_usuario(sesion, usuario_id, datos)


@router.delete(
    "/{usuario_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NO_EXISTE | CONFLICTO,
)
def borrar(sesion: Sesion, usuario_id: UsuarioId) -> None:
    """Borra un usuario que no tenga tareas."""
    crud.borrar_usuario(sesion, usuario_id)
