"""Reglas de la mecánica Racha diaria."""

from datetime import date

from sqlmodel import Session, select

from app.modelos import Intento
from app.servicios.fechas import hoy_colombia


def puntos_del_dia(dia_de_racha: int) -> int:
    """Calcula los puntos obtenidos en la posición indicada de una racha."""

    return min(10 + 5 * (dia_de_racha - 1), 35)


def estado_racha(sesion: Session, nino_id: int, hoy: date) -> dict[str, int]:
    """Calcula rachas y puntos a partir de los días únicos con intentos."""

    fechas = sesion.exec(
        select(Intento.fecha).where(Intento.nino_id == nino_id)
    ).all()
    dias_jugados = sorted({fecha.date() for fecha in fechas})

    racha_mas_larga = 0
    racha_en_curso = 0
    puntos = 0
    dia_anterior: date | None = None

    for dia in dias_jugados:
        if dia_anterior is not None and (dia - dia_anterior).days == 1:
            racha_en_curso += 1
        else:
            racha_en_curso = 1

        racha_mas_larga = max(racha_mas_larga, racha_en_curso)
        puntos += puntos_del_dia(racha_en_curso)
        dia_anterior = dia

    ultimo_dia = dias_jugados[-1] if dias_jugados else None
    if ultimo_dia is None or (hoy - ultimo_dia).days not in (0, 1):
        racha_actual = 0
    else:
        racha_actual = racha_en_curso

    return {
        "racha_actual": racha_actual,
        "racha_mas_larga": racha_mas_larga,
        "puntos": puntos,
    }


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Punto de extensión al registrar un intento; el estado se deriva de intentos."""


def progreso(sesion: Session, nino_id: int) -> dict[str, int]:
    """Devuelve el estado de la mecánica para la fecha actual de Colombia."""

    return estado_racha(sesion, nino_id, hoy_colombia())
