"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.modelos import Nino
from app.rutas.dependencias import SesionDep
from app.servicios import actividades as servicio_actividades
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica
from app.servicios import ninos as servicio_ninos

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)
AVATARES = servicio_ninos.AVATARES


def _plantilla_entrada(request: Request, aviso: str | None = None) -> HTMLResponse:
    return plantillas.TemplateResponse(
        request,
        "entrar.html",
        {"aviso": aviso},
    )


def _nino_de_pagina(request: Request, sesion: SesionDep) -> Nino | None:
    nino_id = request.session.get("nino_id")
    if not isinstance(nino_id, int):
        return None

    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
    return nino


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    nino = _nino_de_pagina(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)

    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {
            "nino": nino,
            "actividades": servicio_actividades.listar_actividades(sesion),
            "progreso": servicio_mecanica.progreso(sesion, nino.id),
        },
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar(request: Request, actividad_id: int, sesion: SesionDep):
    nino = _nino_de_pagina(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)

    actividad = servicio_juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {"actividad": actividad},
    )


@router.post("/salir")
def salir(request: Request):
    request.session.pop("nino_id", None)
    return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/actividades", response_class=HTMLResponse)
def pagina_actividades(
    request: Request,
    sesion: SesionDep,
):
    return plantillas.TemplateResponse(
        request,
        "actividades.html",
        {"actividades": servicio_actividades.listar_actividades(sesion)},
    )


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrada(request: Request):
    return _plantilla_entrada(request)


@router.post("/entrar", response_class=HTMLResponse)
def procesar_codigo(
    request: Request,
    codigo: Annotated[str, Form()],
):
    codigo_normalizado = codigo.strip().upper()
    if not codigo_normalizado:
        return _plantilla_entrada(request, "Escribe el código de tu clase.")
    return RedirectResponse(
        url=f"/entrar/{codigo_normalizado}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def pagina_eleccion_nino(
    request: Request,
    codigo: str,
    sesion: SesionDep,
):
    ninos = servicio_ninos.listar_ninos_de_clase(sesion, codigo.upper())
    if ninos is None:
        return _plantilla_entrada(request, "No encontramos esa clase. Revisa el código.")

    return plantillas.TemplateResponse(
        request,
        "elegir_nino.html",
        {"codigo": codigo.upper(), "ninos": ninos, "avatares": AVATARES},
    )


@router.post("/entrar/{codigo}")
def procesar_entrada_nino(
    request: Request,
    codigo: str,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[servicio_ninos.Avatar, Form()],
    sesion: SesionDep,
):
    nino = servicio_ninos.ingresar_nino(sesion, codigo.upper(), nino_id, avatar)
    if nino is None:
        return _plantilla_entrada(request, "La clase o el alias seleccionado no existe.")

    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
