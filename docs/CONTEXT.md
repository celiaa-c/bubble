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
| `/resultado` (POST) | `templates/paso3.html` | Paso 3: horario generado, una columna por día con sus sesiones (`inicio–fin`, asignatura, color); imprimible a PDF con el navegador |

Si falta algo en el paso 1, `/paso2` vuelve a mostrar `paso1.html` con el error.

## Archivos
- `app.py`: rutas de Flask. Sin lógica de horarios.
- `logica.py`: constantes (`ASIGNATURAS`, `DIAS`, `HORAS`, `COLORES`, `DURACION_POR_METODO`, `DESCANSO_MIN`) y `generar_horario_v2()`.
- `scheduler.py`: utilidades de tiempo (`a_min`, `a_horas`, `repartir_huecos`, `huecos_libres`, `repartir_asignaturas`). `logica.py` las usa para generar el horario y `app.py` usa `a_min` para calcular los totales.
- `tests/`: tests con pytest (`pytest` desde la raíz).
- `templates/`: 4 plantillas HTML con CSS dentro de cada una (estilo provisional).

## Cómo genera el horario hoy (`logica.py`)
- Duración y descanso según el método: `cortas` = 25 min + 5 de descanso, `normal` = 50 + 10, `largas` = 75 + 15.
- Sesiones por día = `max(1, int(horas_max * 60 / duración))` (no cuenta los descansos).
- Ventana de estudio: de lunes a viernes, desde `cole_salida` hasta las 21:00;
  sábado y domingo, desde las 09:00 hasta las 21:00.
- `huecos_libres()` calcula los intervalos libres de cada día a partir de las celdas bloqueadas (cada celda es de una hora)
  y `repartir_huecos()` coloca las sesiones, con su descanso, dentro de cada hueco.
- Si `momento == "tarde"`, se recorren los huecos del día al revés. Solo cambia algo si el día tiene más de un hueco.
- Las asignaturas se reparten por peso (`PESO_POR_NIVEL`: normal = 1, prioritaria = 2) con `repartir_asignaturas()`:
  método del mayor resto y orden sin repetir la anterior cuando se puede. Cada asignatura tiene siempre el mismo color.
- En el paso 1, el botón ★ marca una asignatura elegida como prioritaria (`prioritarias`); `/paso2` la arrastra a `/resultado`.
- Devuelve `semana`: `{dia: [{inicio, fin, asig, color}, ...]}`, siempre con los 7 días y cada día ordenado por `inicio`.
  Un día sin huecos queda con la lista vacía.
- `app.py` suma `fin − inicio` de cada sesión para el total de horas del resultado.
- `cole_entrada` se recoge en el formulario y se usa para premarcar el paso 2, pero `generar_horario_v2()` no la recibe.

## Plazos y objetivos
Los plazos (1 de marzo y 1 de junio) y los objetivos siguientes están en `CLAUDE.md`. **Por confirmar:** a qué se refiere cada plazo.
