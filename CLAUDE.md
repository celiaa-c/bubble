# Scolary

Webapp de horarios inteligentes para estudiantes de ESO/Bachillerato con extraescolares.
Desarrolladora en solitario, nivel intermedio, aprendiendo. Poco tiempo (~4,5 h/semana, variable debido a examenes).
Plazos: 1 de marzo y 1 de junio.

## Stack
- Backend: 
Python 3.14.2
Flask 3.1.3
Werkzeug 3.1.9
- BD: [...]
- Servidor: gunicorn

## Comandos
- Arrancar en local: [comando exacto]
- Tests: tests actuales con pytest en scheduler.py
- Entry point de gunicorn: [módulo:app, p. ej. app:app]   <- por el error que tuviste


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
- Objetivos siguientes: adaptar errores en el horario, convertir el resultado final en horas de comienzo y fin. déspues de eso, comenzar con la creación de perfiles, lo cual te detallaré en su momento.