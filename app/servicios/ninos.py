"""Operaciones de negocio para el ingreso y la identidad de los niños."""

from typing import Literal

from sqlmodel import Session, select

from app.modelos import Clase, Nino

Avatar = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]
AVATARES: tuple[Avatar, ...] = (
    "colibri",
    "tortuga",
    "delfin",
    "jaguar",
    "buho",
    "rana",
)


def obtener_clase(sesion: Session, codigo: str) -> Clase | None:
    """Busca una clase por su código de acceso."""

    return sesion.exec(select(Clase).where(Clase.codigo == codigo)).first()


def listar_ninos_de_clase(sesion: Session, codigo: str) -> list[Nino] | None:
    """Lista por identificador los niños de una clase existente."""

    clase = obtener_clase(sesion, codigo)
    if clase is None:
        return None

    return list(
        sesion.exec(
            select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
        ).all()
    )


def ingresar_nino(
    sesion: Session, codigo: str, nino_id: int, avatar: Avatar
) -> Nino | None:
    """Guarda el avatar si el niño pertenece a la clase indicada."""

    clase = obtener_clase(sesion, codigo)
    if clase is None:
        return None

    nino = sesion.exec(
        select(Nino).where(Nino.id == nino_id, Nino.clase_id == clase.id)
    ).first()
    if nino is None:
        return None

    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return nino
