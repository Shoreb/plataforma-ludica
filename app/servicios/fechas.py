"""Funciones para trabajar con fechas de la plataforma."""

from datetime import date, datetime, timedelta, timezone


def ahora_colombia() -> datetime:
    """Devuelve la hora actual de Colombia sin información de zona horaria."""

    return datetime.now(timezone(timedelta(hours=-5))).replace(tzinfo=None)


def hoy_colombia() -> date:
    """Devuelve la fecha actual de Colombia."""

    return ahora_colombia().date()
