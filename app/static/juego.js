// Flujo de preguntas y retroalimentación del juego.

const pantallaJuego = document.getElementById("pantalla-juego");

if (pantallaJuego) {
  const actividadId = Number(pantallaJuego.dataset.actividadId);
  const progreso = document.getElementById("progreso-preguntas");
  const enunciado = document.getElementById("enunciado-pregunta");
  const opciones = document.getElementById("opciones-pregunta");
  const retroalimentacion = document.getElementById("retroalimentacion");
  const botonSiguiente = document.getElementById("siguiente-pregunta");
  const errorJuego = document.getElementById("error-juego");
  const estadoMecanica = document.getElementById("estado-mecanica");
  let preguntas = [];
  let indicePregunta = 0;
  let aciertos = 0;
  const inicio = Date.now();

  async function solicitarJson(url, opcionesSolicitud = {}) {
    const respuesta = await fetch(url, opcionesSolicitud);
    const datos = await respuesta.json();
    if (!respuesta.ok) {
      throw new Error(datos.detail || "No se pudo completar la solicitud.");
    }
    return datos;
  }

  function mostrarError(error) {
    console.error("No se pudo completar el juego:", error);
    errorJuego.textContent = error.message || "Ocurrió un error al cargar el juego.";
    errorJuego.hidden = false;
  }

  function mostrarPregunta() {
    const pregunta = preguntas[indicePregunta];
    progreso.textContent = `Pregunta ${indicePregunta + 1} de ${preguntas.length}`;
    enunciado.textContent = pregunta.enunciado;
    retroalimentacion.textContent = "";
    botonSiguiente.hidden = true;
    opciones.replaceChildren();

    pregunta.opciones.forEach((opcion) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "boton";
      boton.textContent = opcion;
      boton.addEventListener("click", () => enviarRespuesta(pregunta, opcion));
      opciones.append(boton);
    });
  }

  async function enviarRespuesta(pregunta, respuesta) {
    const botones = opciones.querySelectorAll("button");
    botones.forEach((boton) => {
      boton.disabled = true;
    });

    try {
      const resultado = await solicitarJson(
        `/api/actividades/${actividadId}/respuestas`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ pregunta_id: pregunta.id, respuesta }),
        },
      );
      if (resultado.correcta) {
        aciertos += 1;
        retroalimentacion.textContent = "¡Muy bien!";
      } else {
        retroalimentacion.textContent =
          `La respuesta correcta es: ${resultado.respuesta_correcta}`;
      }
      botonSiguiente.textContent =
        indicePregunta === preguntas.length - 1 ? "Ver resultado" : "Continuar";
      botonSiguiente.hidden = false;
    } catch (error) {
      botones.forEach((boton) => {
        boton.disabled = false;
      });
      mostrarError(error);
    }
  }

  async function terminarActividad() {
    opciones.replaceChildren();
    botonSiguiente.hidden = true;
    progreso.textContent = "Actividad terminada";
    enunciado.textContent = "Guardando tu resultado...";
    const duracionSegundos = Math.floor((Date.now() - inicio) / 1000);

    try {
      await solicitarJson("/api/intentos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          actividad_id: actividadId,
          aciertos,
          total: preguntas.length,
          duracion_segundos: duracionSegundos,
        }),
      });
      enunciado.textContent = `¡Terminaste! Acertaste ${aciertos} de ${preguntas.length}.`;
      retroalimentacion.textContent = "¡Buen trabajo!";
      const resultado = await solicitarJson("/api/progreso");
      document.getElementById("racha-actual").textContent = resultado.racha_actual;
      document.getElementById("racha-mas-larga").textContent =
        resultado.racha_mas_larga;
      document.getElementById("puntos").textContent = resultado.puntos;
      estadoMecanica.hidden = false;
    } catch (error) {
      mostrarError(error);
    }
  }

  botonSiguiente.addEventListener("click", () => {
    if (indicePregunta === preguntas.length - 1) {
      terminarActividad();
      return;
    }
    indicePregunta += 1;
    mostrarPregunta();
  });

  solicitarJson(`/api/actividades/${actividadId}/jugar`)
    .then((actividad) => {
      preguntas = actividad.preguntas;
      if (preguntas.length === 0) {
        throw new Error("Esta actividad todavía no tiene preguntas.");
      }
      mostrarPregunta();
    })
    .catch(mostrarError);
}
