"""Operaciones de negocio para la gestión de actividades."""

from sqlmodel import Session, select

from app.modelos import Actividad, Pregunta


def _representacion_actividad(sesion: Session, actividad: Actividad) -> dict[str, object]:
    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad.id)
        .order_by(Pregunta.id)
    ).all()
    return {
        "id": actividad.id,
        "titulo": actividad.titulo,
        "descripcion": actividad.descripcion,
        "orden": actividad.orden,
        "preguntas": [
            {
                "id": pregunta.id,
                "enunciado": pregunta.enunciado,
                "opciones": pregunta.opciones,
                "respuesta_correcta": pregunta.respuesta_correcta,
            }
            for pregunta in preguntas
        ],
    }


def listar_actividades(
    sesion: Session, buscar: str | None = None
) -> list[dict[str, object]]:
    """Devuelve las actividades ordenadas por su orden, con sus preguntas."""

    consulta = select(Actividad)
    if buscar is not None:
        consulta = consulta.where(Actividad.titulo.icontains(buscar, autoescape=True))
    actividades = sesion.exec(consulta.order_by(Actividad.orden)).all()
    return [_representacion_actividad(sesion, actividad) for actividad in actividades]


def obtener_actividad(sesion: Session, actividad_id: int) -> dict[str, object] | None:
    """Busca una actividad y sus preguntas por identificador."""

    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None
    return _representacion_actividad(sesion, actividad)


def crear_actividad(sesion: Session, datos: dict[str, object]) -> dict[str, object]:
    """Guarda una actividad nueva junto con sus preguntas."""

    preguntas = datos.pop("preguntas")
    actividad = Actividad.model_validate(datos)
    sesion.add(actividad)
    sesion.flush()

    for datos_pregunta in preguntas:
        sesion.add(Pregunta.model_validate({**datos_pregunta, "actividad_id": actividad.id}))

    sesion.commit()
    sesion.refresh(actividad)
    return _representacion_actividad(sesion, actividad)


def actualizar_actividad(
    sesion: Session, actividad_id: int, datos: dict[str, object]
) -> dict[str, object] | None:
    """Reemplaza los datos y las preguntas de una actividad existente."""

    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    preguntas = datos.pop("preguntas")
    actividad.titulo = datos["titulo"]
    actividad.descripcion = datos["descripcion"]
    actividad.orden = datos["orden"]

    preguntas_existentes = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas_existentes:
        sesion.delete(pregunta)
    sesion.flush()

    for datos_pregunta in preguntas:
        sesion.add(Pregunta.model_validate({**datos_pregunta, "actividad_id": actividad_id}))

    sesion.add(actividad)
    sesion.commit()
    sesion.refresh(actividad)
    return _representacion_actividad(sesion, actividad)


def eliminar_actividad(sesion: Session, actividad_id: int) -> bool:
    """Elimina una actividad existente y todas sus preguntas."""

    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return False

    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas:
        sesion.delete(pregunta)
    sesion.delete(actividad)
    sesion.commit()
    return True
