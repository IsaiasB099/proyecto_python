"""Operaciones sobre la base de datos. Esta capa no sabe nada de HTTP."""

from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models import Etiqueta, Tarea, Usuario
from app.schemas import (
    FiltroTareas,
    Pagina,
    Paginacion,
    TareaActualizar,
    TareaCrear,
    UsuarioActualizar,
    UsuarioCrear,
)


class NoEncontrado(Exception):
    """El recurso pedido no existe."""


class Conflicto(Exception):
    """La operación choca con los datos que ya existen."""


def _paginar(
    sesion: Session, consulta: Select[Any], paginacion: Paginacion
) -> Pagina[Any]:
    """Ejecuta la consulta para una sola página y cuenta el total."""
    # El total se cuenta sin ORDER BY porque el orden no lo cambia.
    total = sesion.scalar(
        select(func.count()).select_from(consulta.order_by(None).subquery())
    )
    items = sesion.scalars(
        consulta.offset((paginacion.page - 1) * paginacion.limit).limit(
            paginacion.limit
        )
    ).all()
    return Pagina(
        items=list(items),
        total=total or 0,
        page=paginacion.page,
        limit=paginacion.limit,
        # División hacia arriba: 11 elementos de a 10 son 2 páginas.
        paginas=-(-(total or 0) // paginacion.limit),
    )


# --- Usuarios ---


def obtener_usuario(sesion: Session, usuario_id: int) -> Usuario:
    """Devuelve el usuario o lanza NoEncontrado."""
    usuario = sesion.get(Usuario, usuario_id)
    if usuario is None:
        raise NoEncontrado(f"No existe el usuario {usuario_id}")
    return usuario


def listar_usuarios(sesion: Session, paginacion: Paginacion) -> Pagina[Any]:
    """Lista los usuarios por orden de alta."""
    return _paginar(sesion, select(Usuario).order_by(Usuario.id), paginacion)


def _confirmar(sesion: Session, mensaje_conflicto: str) -> None:
    """Hace commit y traduce una restricción violada a Conflicto."""
    # Se deja que la base decida en vez de consultar antes: entre la consulta
    # y el commit otra petición podría cambiar los datos.
    try:
        sesion.commit()
    except IntegrityError as error:
        sesion.rollback()
        raise Conflicto(mensaje_conflicto) from error


def crear_usuario(sesion: Session, datos: UsuarioCrear) -> Usuario:
    """Crea un usuario; el email no puede repetirse."""
    usuario = Usuario(**datos.model_dump())
    sesion.add(usuario)
    _confirmar(sesion, f"Ya existe un usuario con el email {datos.email}")
    return usuario


def actualizar_usuario(
    sesion: Session, usuario_id: int, datos: UsuarioActualizar
) -> Usuario:
    """Cambia solo los campos enviados."""
    usuario = obtener_usuario(sesion, usuario_id)
    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(usuario, campo, valor)
    _confirmar(sesion, f"Ya existe un usuario con el email {datos.email}")
    return usuario


def borrar_usuario(sesion: Session, usuario_id: int) -> None:
    """Borra un usuario, salvo que tenga tareas."""
    sesion.delete(obtener_usuario(sesion, usuario_id))
    _confirmar(sesion, f"El usuario {usuario_id} tiene tareas; borralas primero")


# --- Tareas ---


def _obtener_o_crear_etiquetas(
    sesion: Session, nombres: list[str]
) -> list[Etiqueta]:
    """Devuelve las etiquetas con esos nombres y crea las que falten."""
    if not nombres:
        return []
    # ON CONFLICT DO NOTHING evita un error si ya existen, o si otra petición
    # crea la misma etiqueta al mismo tiempo.
    unicos = sorted(set(nombres))
    sesion.execute(
        insert(Etiqueta).on_conflict_do_nothing(), [{"nombre": n} for n in unicos]
    )
    consulta = (
        select(Etiqueta).where(Etiqueta.nombre.in_(unicos)).order_by(Etiqueta.nombre)
    )
    return list(sesion.scalars(consulta))


def obtener_tarea(sesion: Session, tarea_id: int) -> Tarea:
    """Devuelve la tarea o lanza NoEncontrado."""
    tarea = sesion.get(Tarea, tarea_id)
    if tarea is None:
        raise NoEncontrado(f"No existe la tarea {tarea_id}")
    return tarea


def listar_tareas(sesion: Session, filtro: FiltroTareas) -> Pagina[Any]:
    """Lista tareas filtradas, ordenadas y paginadas."""
    # selectinload trae las etiquetas de toda la página en una consulta, en
    # vez de hacer una por tarea (el problema "N+1").
    consulta = select(Tarea).options(selectinload(Tarea.etiquetas))
    if filtro.estado is not None:
        consulta = consulta.where(Tarea.estado == filtro.estado)
    if filtro.usuario_id is not None:
        consulta = consulta.where(Tarea.usuario_id == filtro.usuario_id)
    if filtro.etiqueta is not None:
        consulta = consulta.where(
            Tarea.etiquetas.any(Etiqueta.nombre == filtro.etiqueta)
        )

    # `orden` es un enum cerrado, así que getattr solo recibe columnas válidas.
    columna = getattr(Tarea, filtro.orden.removeprefix("-"))
    descendente = filtro.orden.startswith("-")
    # El id desempata: sin él, dos tareas iguales podrían cambiar de lugar
    # entre páginas y aparecer repetidas o no aparecer.
    consulta = consulta.order_by(
        columna.desc() if descendente else columna.asc(), Tarea.id
    )
    return _paginar(sesion, consulta, filtro)


def crear_tarea(sesion: Session, datos: TareaCrear) -> Tarea:
    """Crea una tarea para un usuario existente."""
    obtener_usuario(sesion, datos.usuario_id)
    tarea = Tarea(**datos.model_dump(exclude={"etiquetas"}))
    tarea.etiquetas = _obtener_o_crear_etiquetas(sesion, datos.etiquetas)
    sesion.add(tarea)
    _confirmar(sesion, f"El usuario {datos.usuario_id} ya no existe")
    return tarea


def actualizar_tarea(
    sesion: Session, tarea_id: int, datos: TareaActualizar
) -> Tarea:
    """Cambia solo los campos enviados."""
    tarea = obtener_tarea(sesion, tarea_id)
    cambios = datos.model_dump(exclude_unset=True)
    if "usuario_id" in cambios:
        obtener_usuario(sesion, cambios["usuario_id"])
    if "etiquetas" in cambios:
        cambios["etiquetas"] = _obtener_o_crear_etiquetas(
            sesion, cambios["etiquetas"]
        )
    for campo, valor in cambios.items():
        setattr(tarea, campo, valor)
    _confirmar(sesion, f"El usuario {datos.usuario_id} ya no existe")
    return tarea


def borrar_tarea(sesion: Session, tarea_id: int) -> None:
    """Borra una tarea; sus etiquetas quedan para otras tareas."""
    sesion.delete(obtener_tarea(sesion, tarea_id))
    sesion.commit()
