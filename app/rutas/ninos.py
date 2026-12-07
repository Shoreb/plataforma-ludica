"""Endpoints de la API para el ingreso y la sesión de los niños."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel

from app.modelos import Nino
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import ninos as servicio_ninos

router = APIRouter(tags=["Niños"])


class IngresoNino(BaseModel):
    """Datos necesarios para ingresar a una clase."""

    codigo: str
    nino_id: int
    avatar: servicio_ninos.Avatar


class NinoSalida(BaseModel):
    """Datos públicos de un niño."""

    id: int
    alias: str
    avatar: str


@router.get(
    "/api/clases/{codigo}/ninos",
    response_model=list[NinoSalida],
)
def listar_ninos(codigo: str, sesion: SesionDep) -> list[NinoSalida]:
    """Devuelve los niños de una clase, ordenados por identificador."""

    ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo)
    if ninos is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase no encontrada.",
        )
    return [NinoSalida(id=nino.id, alias=nino.alias, avatar=nino.avatar) for nino in ninos]


@router.post("/api/ingreso", response_model=NinoSalida)
def ingresar(
    datos: IngresoNino,
    request: Request,
    sesion: SesionDep,
) -> NinoSalida:
    """Guarda el avatar y abre la sesión del niño."""

    nino = servicio_ninos.ingresar_nino(
        sesion, datos.codigo, datos.nino_id, datos.avatar
    )
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La clase no existe o el niño no pertenece a ella.",
        )

    request.session["nino_id"] = nino.id
    return NinoSalida(id=nino.id, alias=nino.alias, avatar=nino.avatar)


@router.get("/api/yo", response_model=NinoSalida)
def obtener_nino_actual(
    nino: Annotated[Nino, Depends(nino_actual)],
) -> NinoSalida:
    """Devuelve la identidad del niño que inició sesión."""

    return NinoSalida(id=nino.id, alias=nino.alias, avatar=nino.avatar)


@router.post("/api/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request) -> Response:
    """Cierra la sesión del niño."""

    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
