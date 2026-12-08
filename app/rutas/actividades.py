"""Endpoints para gestionar actividades y sus preguntas."""

from typing import Annotated, Self

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field, field_validator, model_validator
from sqlmodel import Session

from app.db import obtener_sesion
from app.rutas.dependencias import DocenteDep
from app.servicios import actividades as servicio_actividades

router = APIRouter(prefix="/api/actividades", tags=["Actividades"])


class PreguntaEntrada(BaseModel):
    """Datos validados para una pregunta de actividad."""

    enunciado: str
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @model_validator(mode="after")
    def validar_respuesta_correcta(self) -> Self:
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return self


class ActividadEntrada(BaseModel):
    """Datos validados para crear o reemplazar una actividad."""

    titulo: str
    descripcion: str | None = ""
    orden: int
    preguntas: list[PreguntaEntrada] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def validar_titulo(cls, titulo: str) -> str:
        titulo = titulo.strip()
        if not titulo:
            raise ValueError("El título no puede estar vacío.")
        return titulo


class PreguntaSalida(BaseModel):
    """Pregunta persistida en una actividad."""

    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str


class ActividadSalida(BaseModel):
    """Actividad persistida con sus preguntas."""

    id: int
    titulo: str
    descripcion: str | None
    orden: int
    preguntas: list[PreguntaSalida]


@router.get("", response_model=list[ActividadSalida])
def listar_actividades(
    sesion: Annotated[Session, Depends(obtener_sesion)],
    buscar: str | None = None,
) -> list[dict[str, object]]:
    """Lista las actividades ordenadas, incluyendo sus preguntas."""

    return servicio_actividades.listar_actividades(sesion, buscar)


@router.post("", response_model=ActividadSalida, status_code=status.HTTP_201_CREATED)
def crear_actividad(
    datos: ActividadEntrada,
    sesion: Annotated[Session, Depends(obtener_sesion)],
    docente: DocenteDep,
) -> dict[str, object]:
    """Crea una actividad y sus preguntas."""

    return servicio_actividades.crear_actividad(sesion, datos.model_dump())


@router.get("/{actividad_id}", response_model=ActividadSalida)
def obtener_actividad(
    actividad_id: int,
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> dict[str, object]:
    """Devuelve una actividad existente con sus preguntas."""

    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Actividad no encontrada."
        )
    return actividad


@router.put("/{actividad_id}", response_model=ActividadSalida)
def actualizar_actividad(
    actividad_id: int,
    datos: ActividadEntrada,
    sesion: Annotated[Session, Depends(obtener_sesion)],
    docente: DocenteDep,
) -> dict[str, object]:
    """Reemplaza los datos y las preguntas de una actividad existente."""

    actividad = servicio_actividades.actualizar_actividad(
        sesion, actividad_id, datos.model_dump()
    )
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Actividad no encontrada."
        )
    return actividad


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_actividad(
    actividad_id: int,
    sesion: Annotated[Session, Depends(obtener_sesion)],
    docente: DocenteDep,
) -> Response:
    """Elimina una actividad existente y sus preguntas."""

    if not servicio_actividades.eliminar_actividad(sesion, actividad_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Actividad no encontrada."
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
