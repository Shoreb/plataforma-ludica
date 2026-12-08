"""Consultas de progreso para el reporte del docente."""

from sqlalchemy import func
from sqlmodel import Session, select

from app.modelos import Intento, Nino


def progreso_por_nino(
    sesion: Session, alias: str | None = None
) -> list[dict[str, int | str]]:
    """Devuelve intentos, actividades distintas y tiempo acumulado por niño."""

    consulta = (
        select(
            Nino.id,
            Nino.alias,
            Nino.avatar,
            func.count(Intento.id).label("intentos"),
            func.count(func.distinct(Intento.actividad_id)).label(
                "actividades_completadas"
            ),
            func.coalesce(func.sum(Intento.duracion_segundos), 0).label(
                "tiempo_juego_segundos"
            ),
        )
        .outerjoin(Intento, Intento.nino_id == Nino.id)
        .group_by(Nino.id, Nino.alias, Nino.avatar)
        .order_by(Nino.alias)
    )
    if alias is not None:
        consulta = consulta.where(Nino.alias.icontains(alias, autoescape=True))

    return [
        {
            "nino_id": nino_id,
            "alias": alias_nino,
            "avatar": avatar,
            "intentos": intentos,
            "actividades_completadas": actividades_completadas,
            "tiempo_juego_segundos": tiempo_juego_segundos,
        }
        for (
            nino_id,
            alias_nino,
            avatar,
            intentos,
            actividades_completadas,
            tiempo_juego_segundos,
        ) in sesion.exec(consulta).all()
    ]
