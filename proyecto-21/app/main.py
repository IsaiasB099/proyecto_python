"""Arma la aplicación: rutas, errores y creación de tablas."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.crud import Conflicto, NoEncontrado
from app.database import Base, engine
from app.routers import tareas, usuarios


@asynccontextmanager
async def ciclo_de_vida(_app: FastAPI) -> AsyncIterator[None]:
    """Crea las tablas que falten al arrancar el servidor."""
    # Va acá y no al importar el módulo, para que las pruebas puedan importar
    # `app` sin tocar la base real.
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
    title="API de tareas",
    description="CRUD de tareas con usuarios y etiquetas.",
    version="1.0.0",
    lifespan=ciclo_de_vida,
)
app.include_router(usuarios.router)
app.include_router(tareas.router)


# Los errores de crud.py se traducen a HTTP en un único lugar, así las rutas no
# repiten el mismo try/except.
@app.exception_handler(NoEncontrado)
async def responder_404(_peticion: Request, error: NoEncontrado) -> JSONResponse:
    """Convierte NoEncontrado en un 404."""
    return JSONResponse({"detail": str(error)}, status_code=404)


@app.exception_handler(Conflicto)
async def responder_409(_peticion: Request, error: Conflicto) -> JSONResponse:
    """Convierte Conflicto en un 409."""
    return JSONResponse({"detail": str(error)}, status_code=409)
