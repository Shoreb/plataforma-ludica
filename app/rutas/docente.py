"""Rutas de ingreso, salida y páginas del docente."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app.modelos import Docente
from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios import docentes as servicio_docentes
from app.servicios import reporte as servicio_reporte

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(tags=["Docente"])


class CredencialesDocente(BaseModel):
    """Credenciales recibidas por el endpoint de ingreso."""

    usuario: str
    contrasena: str


@router.post("/api/docente/ingreso")
def ingreso_api(
    credenciales: CredencialesDocente,
    request: Request,
    sesion: SesionDep,
) -> dict[str, str]:
    """Autentica al docente e inicia su sesión."""

    docente = servicio_docentes.autenticar(
        sesion, credenciales.usuario, credenciales.contrasena
    )
    if docente is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    request.session["docente_id"] = docente.id
    return {"usuario": docente.usuario}


@router.post("/api/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salida_api(request: Request) -> Response:
    """Finaliza la sesión del docente."""

    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/docente/ingreso", response_class=HTMLResponse)
def pagina_ingreso(request: Request) -> HTMLResponse:
    """Muestra el formulario para ingresar como docente."""

    return plantillas.TemplateResponse(request, "docente_ingreso.html", {"aviso": None})


@router.post("/docente/ingreso", response_class=HTMLResponse)
def procesar_ingreso(
    request: Request,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
    sesion: SesionDep,
) -> Response:
    """Autentica desde el formulario o vuelve a mostrarlo con un aviso."""

    docente = servicio_docentes.autenticar(sesion, usuario, contrasena)
    if docente is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {"aviso": "Usuario o contraseña incorrectos."},
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse(
        url="/docente/reporte",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/api/reporte", tags=["Docente"])
def reporte_api(
    docente: DocenteDep,
    sesion: SesionDep,
    alias: str | None = None,
) -> list[dict[str, int | str]]:
    """Devuelve el progreso de cada niño para el docente autenticado."""

    return servicio_reporte.progreso_por_nino(sesion, alias)


@router.get("/docente/reporte", response_class=HTMLResponse)
def pagina_reporte(
    request: Request,
    sesion: SesionDep,
    alias: str | None = None,
) -> Response:
    """Muestra el progreso de los niños al docente autenticado."""

    docente_id = request.session.get("docente_id")
    if not isinstance(docente_id, int) or sesion.get(Docente, docente_id) is None:
        request.session.pop("docente_id", None)
        return RedirectResponse(
            url="/docente/ingreso",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {
            "filas": servicio_reporte.progreso_por_nino(sesion, alias),
            "alias": alias or "",
        },
    )


@router.post("/docente/salir")
def salir_docente(request: Request) -> RedirectResponse:
    """Finaliza la sesión del docente."""

    request.session.pop("docente_id", None)
    return RedirectResponse(
        url="/docente/ingreso",
        status_code=status.HTTP_303_SEE_OTHER,
    )
