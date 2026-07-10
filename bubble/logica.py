

ASIGNATURAS = [
    "Matemáticas", "Lengua Castellana", "Inglés",
    "Historia / Geografía", "Biología", "FyQ",
    "Filosofía", "Tecnología", "Economía",
    "Francés", "Arte / Plástica", "Otra"
]

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

HORAS = [f"{h:02d}:00" for h in range(7, 23)]

COLORES = [
    "#cce5ff", "#d4edda", "#fff3cd", "#f8d7da",
    "#e2d9f3", "#d1ecf1", "#fde8d8", "#d6f5d6",
    "#fce4ec", "#e8eaf6", "#f3e5f5", "#e0f7fa"
]



def generar_horario(asignaturas, horas_max, metodo, momento, bloqueados):
    """
        Recorre los días y horas libres y coloca sesiones de estudio.

        Parámetros:
          asignaturas — lista de asignaturas elegidas por el alumno
          horas_max   — máximo de horas de estudio al día (número)
          metodo      — "cortas", "largas" o "normal"
          momento     — "manana", "tarde" o "indiferente"
          bloqueados  — conjunto de celdas ocupadas, ej: {"Lunes|08:00", ...}

        Devuelve:
          horario  — diccionario { "Lunes|08:00": {asig, color}, ... }
          duracion — minutos de cada sesión
        """

    if metodo == "cortas":
        duracion = 30
    elif metodo == "largas":
        duracion = 60
    else:
        duracion = 45


    sesiones_por_dia = max(1, int(horas_max * 60 / duracion))


    if momento == "tarde":
        horas_en_orden = list(reversed(HORAS))
    else:
        horas_en_orden = HORAS

    horario = {}
    indice_asig = 0

    for dia in DIAS:
        sesiones_hoy = 0

        for hora in horas_en_orden:
            if sesiones_hoy >= sesiones_por_dia:
                break

            clave = f"{dia}|{hora}"


            if clave not in bloqueados:
                asig  = asignaturas[indice_asig % len(asignaturas)]
                color = COLORES[indice_asig % len(COLORES)]
                horario[clave] = {"asig": asig, "color": color}
                indice_asig += 1
                sesiones_hoy += 1

    return horario, duracion