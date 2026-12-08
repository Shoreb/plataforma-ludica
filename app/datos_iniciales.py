"""Contenido ficticio de ejemplo para iniciar el curso de Lectura."""

import os

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Docente, Nino, Pregunta
from app.servicios.docentes import crear_docente

ALIAS_NINOS = (
    ("Colibrí", "colibri"),
    ("Tortuga", "tortuga"),
    ("Jaguar", "jaguar"),
)

ACTIVIDADES_INICIALES = (
    (
        "La semilla de Lila",
        "Lila, la colibrí, encontró una semilla junto a un sendero seco. La llevó con cuidado "
        "hasta un claro y pidió ayuda a una ardilla para cubrirla con tierra. Cada mañana "
        "compartió unas gotas de agua que recogía en una hoja. Días después nació una planta "
        "con flores; las abejas y las mariposas llegaron, y el claro se llenó de vida.",
        (
            (
                "¿Dónde encontró Lila la semilla?",
                ("Junto a un sendero seco", "Dentro de un árbol", "En el fondo del río"),
                "Junto a un sendero seco",
            ),
            (
                "¿Qué usaba Lila para llevar las gotas de agua?",
                ("Una piedra", "Una hoja", "Una concha"),
                "Una hoja",
            ),
            (
                "¿Para qué pidió Lila ayuda a la ardilla?",
                (
                    "Para esconder las flores",
                    "Para cubrir la semilla con tierra",
                    "Para buscar otro sendero",
                ),
                "Para cubrir la semilla con tierra",
            ),
            (
                "¿Qué pasó después de que nació la planta con flores?",
                (
                    "Llegaron abejas y mariposas",
                    "El sendero se llenó de nieve",
                    "Lila se llevó la planta",
                ),
                "Llegaron abejas y mariposas",
            ),
            (
                "¿Qué idea sobre Lila está mejor apoyada por el cuento?",
                (
                    "Cuidar algo con paciencia puede ayudar a que crezca",
                    "Las semillas crecen mejor si nadie las riega",
                    "Las flores solo aparecen en los senderos",
                ),
                "Cuidar algo con paciencia puede ayudar a que crezca",
            ),
        ),
    ),
    (
        "Nara sigue las huellas",
        "Nara, la tortuga, encontró huellas pequeñas junto al estanque. La lluvia había borrado "
        "parte del camino. Nara siguió las huellas hasta unos juncos y escuchó un graznido bajito. "
        "Allí halló un patito escondido. La tortuga lo acompañó despacio hasta la orilla, donde "
        "su mamá lo esperaba. Al reunirse, el patito dio un salto de alegría y Nara volvió a casa.",
        (
            (
                "¿Dónde encontró Nara las huellas pequeñas?",
                ("Junto al estanque", "En la cima de una montaña", "Dentro de una cueva"),
                "Junto al estanque",
            ),
            (
                "¿Qué había borrado parte del camino?",
                ("El viento", "La lluvia", "Un grupo de mariposas"),
                "La lluvia",
            ),
            (
                "¿Qué encontró Nara entre los juncos?",
                ("Un patito escondido", "Una caja de semillas", "Una rana dormida"),
                "Un patito escondido",
            ),
            (
                "¿Qué ocurrió justo después de que Nara encontró al patito?",
                (
                    "Lo acompañó hasta la orilla",
                    "Volvió sola a casa",
                    "Se puso a buscar más huellas",
                ),
                "Lo acompañó hasta la orilla",
            ),
            (
                "¿Qué opinión sobre Nara está mejor apoyada por el cuento?",
                (
                    "Su paciencia le ayudó a encontrar y acompañar al patito",
                    "Se apuró y dejó al patito entre los juncos",
                    "Prefirió jugar bajo la lluvia",
                ),
                "Su paciencia le ayudó a encontrar y acompañar al patito",
            ),
        ),
    ),
    (
        "Tano comparte su refugio",
        "Tano, el jaguar, reunió hojas grandes para hacer un techo bajo un árbol. Cuando empezó "
        "a llover, un armadillo y un tucán llegaron empapados. Tano los invitó a refugiarse. Una "
        "ráfaga desprendió varias hojas del techo, así que los tres buscaron otras y lo repararon "
        "juntos. Cuando salió el sol, cada uno siguió su camino agradecido.",
        (
            (
                "¿Qué reunió Tano para hacer un techo?",
                ("Hojas grandes", "Piedras redondas", "Ramas con frutos"),
                "Hojas grandes",
            ),
            (
                "¿Quiénes llegaron empapados cuando empezó a llover?",
                (
                    "Una ardilla y una tortuga",
                    "Un armadillo y un tucán",
                    "Dos colibríes",
                ),
                "Un armadillo y un tucán",
            ),
            (
                "¿Por qué los tres repararon el techo juntos?",
                (
                    "Una ráfaga había desprendido varias hojas",
                    "Querían construir un estanque",
                    "El sol había secado el árbol",
                ),
                "Una ráfaga había desprendido varias hojas",
            ),
            (
                "¿Qué pasó cuando salió el sol?",
                (
                    "Cada animal siguió su camino agradecido",
                    "La lluvia se hizo más fuerte",
                    "Tano se llevó el techo",
                ),
                "Cada animal siguió su camino agradecido",
            ),
            (
                "¿Qué idea sobre compartir está mejor apoyada por el cuento?",
                (
                    "Ayudarse puede hacer más fácil resolver un problema",
                    "Es mejor esconder el refugio de los demás",
                    "Solo quien construye algo puede repararlo",
                ),
                "Ayudarse puede hacer más fácil resolver un problema",
            ),
        ),
    ),
)


def cargar_datos_iniciales(sesion: Session) -> None:
    """Carga los datos de ejemplo solo cuando todavía no existe ninguna clase."""

    if sesion.exec(select(Clase).limit(1)).first() is not None:
        return

    clase = Clase(nombre="Club de Lectura", codigo="LECT01")
    sesion.add(clase)
    sesion.flush()
    if clase.id is None:
        raise RuntimeError("No se pudo asignar un identificador a la clase inicial.")

    for alias, avatar in ALIAS_NINOS:
        sesion.add(Nino(alias=alias, avatar=avatar, clase_id=clase.id))

    for orden, (titulo, descripcion, preguntas) in enumerate(ACTIVIDADES_INICIALES, start=1):
        actividad = Actividad(titulo=titulo, descripcion=descripcion, orden=orden)
        sesion.add(actividad)
        sesion.flush()
        if actividad.id is None:
            raise RuntimeError(f"No se pudo asignar un identificador a {titulo}.")

        for enunciado, opciones, respuesta_correcta in preguntas:
            sesion.add(
                Pregunta(
                    enunciado=enunciado,
                    opciones=list(opciones),
                    respuesta_correcta=respuesta_correcta,
                    actividad_id=actividad.id,
                )
            )

    sesion.commit()


def crear_docente_inicial(sesion: Session) -> None:
    """Crea el docente inicial si hay contraseña configurada y aún no hay docentes."""

    contrasena = os.getenv("DOCENTE_CONTRASENA")
    if not contrasena or sesion.exec(select(Docente).limit(1)).first() is not None:
        return
    crear_docente(sesion, "docente", contrasena)
