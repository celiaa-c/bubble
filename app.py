import os

from flask import Flask, render_template, request
from logica import ASIGNATURAS, DIAS, DURACION_POR_METODO, HORAS, generar_horario_v2
from scheduler import a_min

app = Flask(__name__)

@app.route("/")
def bienvenida():
    return render_template("index.html")

@app.route("/cuestionario")
def inicio():
    return render_template("paso1.html", asignaturas=ASIGNATURAS, error=None, form_data={}, asignaturas_sel=[], prioritarias_sel=[])



@app.route("/paso2", methods=["GET", "POST"])
def paso2():

    asignaturas = request.form.getlist("asignaturas")
    prioritarias = [a for a in request.form.getlist("prioritarias") if a in asignaturas]
    metodo      = request.form.get("metodo", "")
    momento     = request.form.get("momento", "")
    form_data   = request.form.to_dict()  # nombre, curso, horas_max, metodo, momento, cole_entrada, cole_salida


    if not asignaturas:
        return render_template(
            "paso1.html",
            asignaturas=ASIGNATURAS,
            error="Por favor, selecciona al menos una asignatura.",
            form_data=form_data,
            asignaturas_sel=asignaturas,
            prioritarias_sel=prioritarias
        )
    if not metodo or not momento:
        return render_template(
            "paso1.html",
            asignaturas=ASIGNATURAS,
            error="Por favor, responde todas las preguntas.",
            form_data=form_data,
            asignaturas_sel=asignaturas,
            prioritarias_sel=prioritarias
        )

    return render_template(
        "paso2.html",
        nombre       = request.form.get("nombre", ""),
        curso        = request.form.get("curso", ""),
        horas_max    = request.form.get("horas_max", "2"),
        metodo       = metodo,
        momento      = momento,
        cole_entrada = request.form.get("cole_entrada", "08:00"),
        cole_salida  = request.form.get("cole_salida",  "15:00"),
        asignaturas  = asignaturas,
        prioritarias = prioritarias,
        dias         = DIAS,
        horas        = HORAS
    )

METODOS  = tuple(DURACION_POR_METODO)    # ("cortas", "normal", "largas")
MOMENTOS = ("manana", "tarde", "indiferente")


def validar_resultado(form):
    """Comprueba los datos que llegan a /resultado.

    Devuelve (datos, None) si todo es válido, o (None, mensaje) si no.
    Los valores que faltan toman el mismo valor por defecto que antes.
    """
    try:
        horas_max = float(form.get("horas_max", 2))
    except ValueError:
        return None, "Las horas máximas por día no son válidas."
    # Si es "nan" o "inf", esta comparación también falla y lo rechaza.
    if not 0 < horas_max <= 24:
        return None, "Las horas máximas por día no son válidas."

    metodo = form.get("metodo", "normal")
    if metodo not in METODOS:
        return None, "El método de estudio no es válido."

    momento = form.get("momento", "indiferente")
    if momento not in MOMENTOS:
        return None, "El momento de estudio no es válido."

    asignaturas = form.getlist("asignaturas")
    if not asignaturas:
        return None, "Por favor, selecciona al menos una asignatura."
    if any(a not in ASIGNATURAS for a in asignaturas):
        return None, "Hay una asignatura que no es válida."

    # Una estrella en una asignatura no elegida no es un error: se ignora.
    prioritarias = [a for a in form.getlist("prioritarias") if a in asignaturas]

    cole_salida = form.get("cole_salida", "15:00")
    if cole_salida not in HORAS:
        return None, "La hora de salida del colegio no es válida."

    return {
        "horas_max":   horas_max,
        "metodo":      metodo,
        "momento":     momento,
        "asignaturas": asignaturas,
        "prioritarias": prioritarias,
        "cole_salida": cole_salida,
    }, None


#p3
@app.route("/resultado", methods=["POST"])
def resultado():

    datos, error = validar_resultado(request.form)
    if error:
        return render_template(
            "paso1.html",
            asignaturas=ASIGNATURAS,
            error=error,
            form_data=request.form.to_dict(),
            asignaturas_sel=request.form.getlist("asignaturas"),
            prioritarias_sel=request.form.getlist("prioritarias")
        ), 400

    nombre      = request.form.get("nombre", "")
    horas_max   = datos["horas_max"]
    metodo      = datos["metodo"]
    momento     = datos["momento"]
    asignaturas = datos["asignaturas"]
    prioritarias = datos["prioritarias"]
    bloqueados  = set(request.form.getlist("bloqueado"))  # ej: {"Lunes|08:00", ...}

    cole_salida = datos["cole_salida"]

    semana   = generar_horario_v2(asignaturas, horas_max, metodo, momento, bloqueados, cole_salida, prioritarias=prioritarias)
    duracion = DURACION_POR_METODO.get(metodo, 50)

    # semana = {"Lunes": [{"inicio": "15:00", "fin": "15:50", "asig": ..., "color": ...}, ...], ...}
    sesiones       = [s for dia in DIAS for s in semana[dia]]
    total_sesiones = len(sesiones)
    total_minutos  = sum(a_min(s["fin"]) - a_min(s["inicio"]) for s in sesiones)
    total_horas    = round(total_minutos / 60, 1)

    # Con menos sesiones que asignaturas, alguna se queda fuera: se avisa.
    con_sesion = {s["asig"] for s in sesiones}
    sin_sesion = [a for a in asignaturas if a not in con_sesion]

    return render_template(
        "paso3.html",
        nombre          = nombre,
        dias            = DIAS,
        asignaturas_str = ", ".join(asignaturas),
        prioritarias    = prioritarias,
        sin_sesion      = sin_sesion,
        duracion        = duracion,
        total_sesiones  = total_sesiones,
        total_horas     = total_horas,
        semana          = semana,
    )



if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")