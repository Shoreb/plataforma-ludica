"""Endpoints de la API para jugar y registrar resultados."""

from datetime import datetime
from typing import Annotated, Self

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, model_validator

from app.modelos import Nino
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica

router = APIRouter(tags=["Juego"])


class RespuestaEntrada(BaseModel):
    """Respuesta enviada por un niño para una pregunta."""

    pregunta_id: int
    respuesta: str


class IntentoEntrada(BaseModel):
    """Datos validados para registrar una actividad terminada."""

    actividad_id: int
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def validar_aciertos(self) -> Self:
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden superar el total de preguntas.")
        return self


class IntentoSalida(BaseModel):
    """Resultado persistido de una actividad completada."""

    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: float
    fecha: datetime


@router.get("/api/actividades/{actividad_id}/jugar")
def obtener_actividad(
    actividad_id: int,
    sesion: SesionDep,
    _: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, object]:
    """Entrega las preguntas de una actividad sin incluir sus respuestas."""

    actividad = servicio_juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.post("/api/actividades/{actividad_id}/respuestas")
def responder_pregunta(
    actividad_id: int,
    datos: RespuestaEntrada,
    sesion: SesionDep,
    _: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, object]:
    """Revisa una respuesta y devuelve retroalimentación inmediata."""

    resultado = servicio_juego.revisar_respuesta(
        sesion, actividad_id, datos.pregunta_id, datos.respuesta
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La pregunta no pertenece a esta actividad.",
        )
    return resultado


@router.post(
    "/api/intentos",
    response_model=IntentoSalida,
    status_code=status.HTTP_201_CREATED,
)
def crear_intento(
    datos: IntentoEntrada,
    sesion: SesionDep,
    nino: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, object]:
    """Registra el intento completo del niño que inició sesión."""

    intento = servicio_juego.registrar_intento(
        sesion,
        nino.id,
        datos.actividad_id,
        datos.aciertos,
        datos.total,
        datos.duracion_segundos,
    )
    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    servicio_mecanica.al_registrar_intento(sesion, nino.id)
    return intento


@router.get("/api/progreso")
def obtener_progreso(
    sesion: SesionDep,
    nino: Annotated[Nino, Depends(nino_actual)],
) -> dict[str, int]:
    """Devuelve el progreso de la mecánica para el niño que inició sesión."""

    return servicio_mecanica.progreso(sesion, nino.id)
