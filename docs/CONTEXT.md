# Contexto de Scolary

Hechos verificados en el código (a fecha de 2026-12-08). Lo que no se pueda comprobar en el código
va marcado como **por confirmar**.

## Qué es
Webapp que genera un horario de estudio semanal para estudiantes de ESO/Bachillerato con extraescolares.
Sin base de datos ni cuentas de usuario: todo viaja en formularios entre pasos.

## Flujo de la app
| Ruta | Archivo | Qué hace |
|---|---|---|
| `/` | `templates/index.html` | Bienvenida |
| `/cuestionario` | `templates/paso1.html` | Paso 1: nombre, curso, horas máx./día, asignaturas, método, momento, horario del cole |
| `/paso2` (POST) | `templates/paso2.html` | Paso 2: la usuaria marca las celdas ocupadas (el horario del cole viene premarcado) |
| `/resultado` (POST) | `templates/paso3.html` | Paso 3: horario generado, imprimible a PDF con el navegador |

Si falta algo en el paso 1, `/paso2` vuelve a mostrar `paso1.html` con el error.

## Archivos
- `app.py`: rutas de Flask. Sin lógica de horarios.
- `logica.py`: constantes (`ASIGNATURAS`, `DIAS`, `HORAS`, `COLORES`) y `generar_horario()`.
- `scheduler.py`: utilidades de tiempo (`a_min`, `a_horas`, `repartir_huecos`). **Aún no las usa la app.**
- `tests/`: tests con pytest (`pytest` desde la raíz).
- `templates/`: 4 plantillas HTML con CSS dentro de cada una (estilo provisional).

## Cómo genera el horario hoy (`logica.py`)
- Duración de sesión según el método: `cortas` = 30 min, `largas` = 60 min, resto = 45 min.
- Sesiones por día = `max(1, int(horas_max * 60 / duración))`.
- Ventana de estudio: de lunes a viernes, desde `cole_salida` hasta las 21:00 (sin incluirla);
  sábado y domingo, desde las 09:00 hasta las 21:00.
- Si `momento == "tarde"`, se recorren las horas del día al revés. Con `manana` e `indiferente` el orden es el mismo.
- Las asignaturas se reparten por turnos (round-robin) y las celdas bloqueadas se saltan.
- Cada sesión ocupa **una celda de una hora**, sea cual sea su duración. La duración solo cambia cuántas sesiones caben al día.
- `cole_entrada` se recoge en el formulario y se usa para premarcar el paso 2, pero `generar_horario()` no la recibe.

## Plazos y objetivos
Los plazos (1 de marzo y 1 de junio) y los objetivos siguientes están en `CLAUDE.md`. **Por confirmar:** a qué se refiere cada plazo.
