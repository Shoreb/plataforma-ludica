# Plataforma lúdica de cursos para niños

## Descripción

Plataforma web para que niños de clubes escolares practiquen comprensión lectora entre sesiones. El curso del proyecto es **Lectura** y la mecánica de motivación es **Racha diaria**. Está dirigida a dos roles: el docente, que administra actividades y consulta el progreso, y los niños, que ingresan con un código de clase, un alias y un avatar, sin correo electrónico.

## Funcionalidades

- **H1. Gestionar las actividades del curso:** el docente crea, consulta y modifica actividades con al menos cinco preguntas de opción múltiple, cada una con una sola respuesta correcta.
- **H2. Iniciar con contenido del curso:** si la base de datos está vacía, la aplicación carga una clase de ejemplo, tres actividades de Lectura y tres niños ficticios; si ya contiene datos, no los duplica.
- **H3. Entrar con código de clase, alias y avatar:** cada niño se identifica mediante el código de su clase, selecciona su alias y elige uno de los seis avatares disponibles, sin correo.
- **H4. Resolver una actividad y conocer el resultado:** el niño recibe retroalimentación al responder y, al completar todas las preguntas, se registra el intento con sus aciertos, el total de preguntas, la duración y la fecha.
- **H5. Aplicar la regla de la mecánica:** cada día jugado cuenta una vez según la fecha de Colombia; la racha determina los puntos diarios y se conservan los puntos acumulados y las rachas.
- **H6. Consultar el progreso de cada niño:** el docente consulta aciertos, porcentaje de aciertos, actividades completadas sin repetir, tiempo de juego, racha actual, racha más larga y puntos.

## Requisitos

- Python 3.11 o posterior.
- Git para obtener el código fuente.
- PowerShell en Windows para seguir los comandos de ejecución local de esta guía.
- Conexión a Internet para instalar las dependencias.

La aplicación utiliza FastAPI, SQLModel, Jinja2 y SQLite de forma predeterminada. Las dependencias de desarrollo incluyen pytest y Ruff.

## Ejecución local

Desde PowerShell, en la carpeta del proyecto, se crea el entorno virtual:

```powershell
python -m venv .venv
```

Se activa el entorno:

```powershell
.\.venv\Scripts\Activate.ps1
```

Se instalan las dependencias de ejecución y desarrollo:

```powershell
python -m pip install -r requirements-dev.txt
```

Se definen las variables necesarias para esta sesión de PowerShell. Los valores entre corchetes son ejemplos y deben reemplazarse por valores privados:

```powershell
$env:SECRET_KEY = "[clave secreta para desarrollo]"
$env:DOCENTE_CONTRASENA = "[contraseña del docente]"
```

Se inicia el servidor local:

```powershell
python -m uvicorn app.main:app --reload
```

La aplicación queda disponible en `http://127.0.0.1:8000` y la documentación interactiva de la API en `http://127.0.0.1:8000/docs`.

## Pruebas

Desde la raíz del proyecto y con el entorno virtual activado, se ejecutan las pruebas:

```powershell
python -m pytest -v
```

La revisión de estilo se ejecuta con Ruff:

```powershell
ruff check .
```

## Despliegue

El archivo `render.yaml` configura un servicio web de Python en Render, instala `requirements.txt`, inicia Uvicorn y utiliza `/salud` como comprobación de disponibilidad. Para desplegar:

1. Se publica el repositorio en GitHub y se crea en Render un servicio a partir del Blueprint definido en `render.yaml`.
2. Se configura `DOCENTE_CONTRASENA` en las variables de entorno del servicio. Render genera `SECRET_KEY` según la configuración del Blueprint.
3. Se espera a que el despliegue termine y se comprueba que el servicio responda en su dirección asignada.

El CI de GitHub Actions se ejecuta en cada cambio a `main` y en las solicitudes de integración. Instala las dependencias de desarrollo y verifica Ruff, pytest y el inicio de la aplicación mediante `/salud`. Render despliega automáticamente cuando las comprobaciones correspondientes pasan.

## Dirección pública

La dirección pública configurada en `URL_PUBLICA` de `app/proyecto.py` es:

<https://plataforma-ludica-dfuw.onrender.com>

## Limitaciones conocidas

- En Render, la aplicación utiliza SQLite sobre el disco temporal del servicio. En el plan gratuito, ese disco se borra con cada despliegue y cuando el servicio se reactiva después de una suspensión por inactividad. Al borrarse la base de datos, se pierden los intentos registrados.
- Al iniciar con una base de datos vacía, la aplicación carga nuevamente el contenido inicial. También crea el docente inicial si `DOCENTE_CONTRASENA` está configurada y todavía no existe un docente.
- `GET /api/actividades` es un endpoint público e incluye las respuestas correctas de las preguntas.
- Los aciertos de cada intento los envía el navegador al servidor; por tanto, ese valor no constituye una verificación independiente del lado del servidor.
