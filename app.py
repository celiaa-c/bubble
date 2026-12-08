import os

from flask import Flask, render_template, request
from logica import ASIGNATURAS, DIAS, HORAS, generar_horario

app = Flask(__name__)

@app.route("/")
def bienvenida():
    return render_template("index.html")

@app.route("/cuestionario")
def inicio():
    return render_template("paso1.html", asignaturas=ASIGNATURAS, error=None, form_data={}, asignaturas_sel=[])



@app.route("/paso2", methods=["GET", "POST"])
def paso2():

    asignaturas = request.form.getlist("asignaturas")
    metodo      = request.form.get("metodo", "")
    momento     = request.form.get("momento", "")
    form_data   = request.form.to_dict()  # nombre, curso, horas_max, metodo, momento, cole_entrada, cole_salida


    if not asignaturas:
        return render_template(
            "paso1.html",
            asignaturas=ASIGNATURAS,
            error="Por favor, selecciona al menos una asignatura.",
            form_data=form_data,
            asignaturas_sel=asignaturas
        )
    if not metodo or not momento:
        return render_template(
            "paso1.html",
            asignaturas=ASIGNATURAS,
            error="Por favor, responde todas las preguntas.",
            form_data=form_data,
            asignaturas_sel=asignaturas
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
        dias         = DIAS,
        horas        = HORAS
    )

#p3
@app.route("/resultado", methods=["POST"])
def resultado():

    nombre      = request.form.get("nombre", "")
    horas_max   = float(request.form.get("horas_max", 2))
    metodo      = request.form.get("metodo", "normal")
    momento     = request.form.get("momento", "indiferente")
    asignaturas = request.form.getlist("asignaturas")
    bloqueados  = set(request.form.getlist("bloqueado"))  # ej: {"Lunes|08:00", ...}

    cole_salida = request.form.get("cole_salida", "15:00")

    horario, duracion = generar_horario(asignaturas, horas_max, metodo, momento, bloqueados, cole_salida)

    total_sesiones = len(horario)
    total_horas    = round(total_sesiones * duracion / 60, 1)

    return render_template(
        "paso3.html",
        nombre          = nombre,
        dias            = DIAS,
        horas           = HORAS,
        asignaturas_str = ", ".join(asignaturas),
        duracion        = duracion,
        total_sesiones  = total_sesiones,
        total_horas     = total_horas,
        bloqueados      = bloqueados,
        horario         = horario,

    )



if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")