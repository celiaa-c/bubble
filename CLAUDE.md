# Scolary

Webapp de horarios inteligentes para estudiantes de ESO/Bachillerato con extraescolares.
Desarrolladora en solitario, nivel intermedio, aprendiendo. Poco tiempo (~4,5 h/semana, variable debido a examenes).
Plazos: 1 de marzo y 1 de junio.

## Stack
- Backend: 
Python 3.14.2
Flask 3.1.3
Werkzeug 3.1.9
- BD: ninguna por ahora (los datos viajan en formularios entre pasos)
- Servidor: gunicorn

## Comandos
- Instalar: `python -m venv venv`, activarlo y `pip install -r requirements-dev.txt` (en producción basta `requirements.txt`)
- Arrancar en local: `python app.py` (añade `FLASK_DEBUG=1` para modo desarrollo)
- Tests: `pytest` desde la raíz (los tests están en `tests/`, la config en `pytest.ini`)
- Entry point de gunicorn: `gunicorn app:app`

## Estructura
- `app.py`: rutas de Flask (`/`, `/cuestionario`, `/paso2`, `/resultado`)
- `logica.py`: constantes y `generar_horario_v2()`, que es lo que usa la app (devuelve `semana`: sesiones por día con `inicio`, `fin`, `asig`, `color`)
- `scheduler.py`: utilidades de tiempo (`a_min`, `a_horas`, `repartir_huecos`, `huecos_libres`) que usa `logica.py`
- `templates/`: `index.html` y `paso1-3.html`
- `tests/` y `docs/`


## Convenciones
Estilo será juvenil, contemplando el uso de pixel art, colores entre azul, verde esmeralda y dorado. Actualmente el estilo en templates es provisional

## Cómo quiero que trabajes
- Cambios pequeños, una tarea por vez. No refactorices cosas que no te pida.
- Antes de cambios grandes o que toquen varios archivos: enséñame el plan y espera confirmación.
- No instales dependencias nuevas sin preguntarme.
- Soy nivel principiante-intermedia: explica los conceptos nuevos. Tras cada cambio de código añade una nota
  "Why" de 2-3 líneas (concepto o decisión clave), o una pregunta para que razone. 
  Omítela si escribo "just code".
- Sé directo: señala bugs, riesgos de seguridad y malas decisiones de arquitectura.

## Contexto del proyecto
@docs/CONTEXT.md
@docs/DECISIONS.md

## Estado actual
- MVP más basico, permite crear horarios basándose en información adquirida en una tabla rellenada por el usuario
- Pendiente conocido: `cole_entrada` se recoge pero `generar_horario_v2()` no lo usa.
- `/resultado` valida su entrada con `validar_resultado()` (app.py): si algo no es válido devuelve `paso1.html` con el error y código 400. `/paso2` valida menos (solo comprueba que haya asignaturas, método y momento).
- Objetivos siguientes: adaptar errores en el horario, convertir el resultado final en horas de comienzo y fin. déspues de eso, comenzar con la creación de perfiles, lo cual te detallaré en su momento.