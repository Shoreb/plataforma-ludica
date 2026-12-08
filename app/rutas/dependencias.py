"""Dependencias compartidas por las rutas de la aplicación."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente, Nino

SesionDep = Annotated[Session, Depends(obtener_sesion)]


def nino_actual(request: Request, sesion: SesionDep) -> Nino:
    """Obtiene el niño de la sesión o responde que no hay ingreso activo."""

    nino_id = request.session.get("nino_id")
    if not isinstance(nino_id, int):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No hay un niño en la sesión.",
        )

    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No hay un niño en la sesión.",
        )
    return nino


def docente_actual(request: Request, sesion: SesionDep) -> Docente:
    """Obtiene el docente de la sesión o responde que no hay ingreso activo."""

    docente_id = request.session.get("docente_id")
    if not isinstance(docente_id, int):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No hay un docente en la sesión.",
        )

    docente = sesion.get(Docente, docente_id)
    if docente is None:
        request.session.pop("docente_id", None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No hay un docente en la sesión.",
        )
    return docente


DocenteDep = Annotated[Docente, Depends(docente_actual)]
