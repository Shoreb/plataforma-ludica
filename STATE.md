# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

- Especificación del MVP terminada: se definieron las seis historias H1-H6 en specs/spec.md con criterios Dado/Cuando/Entonces.
- Modelo de datos terminado: están implementadas las tablas Clase, Nino, Actividad, Pregunta e Intento, junto con la conexión, creación de tablas y diagrama entidad-relación.
- API de actividades terminada: implementado el CRUD de actividades y sus preguntas con validaciones, rutas REST y servicio de negocio.
- Carga inicial terminada: al iniciar se cargan, solo si la base está vacía, una clase de ejemplo, tres actividades de cinco preguntas y tres niños ficticios.
- Entrada del niño implementada: selección de clase, alias y avatar; sesión Starlette y endpoints de identidad/salida.
- El repositorio está publicado en GitHub, el CI está en verde y /salud, /docs y la página de inicio están disponibles.
- La pantalla de juego está implementada: preguntas seguras, retroalimentación del servidor, registro del intento y páginas para jugar.
- La mecánica Racha diaria calcula rachas y puntos desde los días con intentos, expone GET /api/progreso y muestra el estado al niño antes y después de jugar.
- El acceso del docente usa hashes PBKDF2-SHA-256, sesiones firmadas y autorización para crear, modificar y eliminar actividades; el docente inicial se crea desde DOCENTE_CONTRASENA.
- El reporte del docente agrega intentos, actividades distintas y tiempo de juego por niño, con filtro por alias y página protegida por sesión.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-08 | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto. |
| 2026-11-10 | Completar AGENTS.md y STATE.md | Mantener visibles el contexto operativo y el estado real de la sesión. |
| 2026-11-11 | Exponer GET /api/version con respuesta {"version": ...} | Permite consultar la versión desde la constante central app.proyecto.VERSION; el contrato se verifica con TestClient. |
| 2026-12-01 | Especificar exactamente las historias H1-H6 y prevalecer las respuestas del cliente | Delimita el MVP de Lectura y evita criterios ambiguos o funcionalidades fuera de alcance. |
| 2026-12-01 | Modelar Clase, Nino, Actividad, Pregunta e Intento con SQLModel y guardar las opciones como JSON | Representa el contrato de datos y permite persistir preguntas con opciones sin crear tablas adicionales. |
| 2026-12-01 | Implementar el CRUD de actividades en rutas y separar la lógica en app/servicios/actividades.py | Mantiene una API REST clara y valida las actividades y preguntas antes de persistirlas. |
| 2026-12-01 | Cargar una clase, tres actividades de cinco preguntas y tres niños solo cuando no existan clases | Proporciona contenido inicial utilizable sin duplicar datos en reinicios posteriores. |
| 2026-12-07 | Implementar el ingreso del niño con código de clase, alias, avatar y sesión Starlette | Permite identificar al niño para iniciar el juego y las operaciones autenticadas posteriores. |
| 2026-12-07 | Registrar el juego mediante endpoints autenticados y guardar la fecha de intentos en hora local de Colombia | Mantiene las respuestas correctas en el servidor hasta que el niño responde y permite auditar cuándo completó la actividad. |
| 2026-12-07 | Calcular la mecánica Racha diaria desde los intentos y exponer el progreso autenticado | Evita almacenar estados duplicados y muestra racha y puntos actualizados en las pantallas del niño. |
| 2026-12-07 | Autenticar al docente con PBKDF2-SHA-256 y exigir su sesión para mutar actividades | Protege las credenciales y restringe las operaciones de gestión del curso. |

## Siguiente paso

El reporte de progreso del docente está implementado y validado: 80 pruebas aprobadas, incluidas las de aceptación, y Ruff sin errores. También se verificó la conversión a minutos y la salida del docente.
