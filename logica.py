
ASIGNATURAS = [
    "Matemáticas", "Lengua Castellana", "Inglés",
    "Historia / Geografía", "Biología", "FyQ",
    "Filosofía", "Tecnología", "Economía",
    "Francés", "Arte / Plástica", "Otra"
]

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

HORAS = [f"{h:02d}:00" for h in range(7, 23)]

# Ventana en la que se permite estudiar.
# Las cadenas "HH:00" se comparan bien con < y >= porque tienen siempre dos dígitos.
DIAS_COLE          = DIAS[:5]   # lunes a viernes
HORA_FIN_ESTUDIO   = "21:00"    # ninguna sesión empieza a esta hora ni después
HORA_INICIO_FINDE  = "09:00"    # sábado y domingo no hay cole: no empezar de madrugada

COLORES = [
    "#cce5ff", "#d4edda", "#fff3cd", "#f8d7da",
    "#e2d9f3", "#d1ecf1", "#fde8d8", "#d6f5d6",
    "#fce4ec", "#e8eaf6", "#f3e5f5", "#e0f7fa"
]



def horas_de_estudio(dia, cole_salida):
    """Horas en las que se puede colocar estudio ese día.

    De lunes a viernes: desde que termina el cole hasta HORA_FIN_ESTUDIO.
    Fin de semana: desde HORA_INICIO_FINDE hasta HORA_FIN_ESTUDIO.
    """
    inicio = cole_salida if dia in DIAS_COLE else HORA_INICIO_FINDE
    return [h for h in HORAS if inicio <= h < HORA_FIN_ESTUDIO]


def generar_horario(asignaturas, horas_max, metodo, momento, bloqueados, cole_salida="15:00"):
    """
        Recorre los días y horas libres y coloca sesiones de estudio.

        Parámetros:
          asignaturas — lista de asignaturas elegidas por el alumno
          horas_max   — máximo de horas de estudio al día (número)
          metodo      — "cortas", "largas" o "normal"
          momento     — "manana", "tarde" o "indiferente"
          bloqueados  — conjunto de celdas ocupadas, ej: {"Lunes|08:00", ...}
          cole_salida — hora a la que termina el cole, ej: "15:00"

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


    horario = {}
    indice_asig = 0

    for dia in DIAS:
        sesiones_hoy = 0

        horas_en_orden = horas_de_estudio(dia, cole_salida)
        if momento == "tarde":
            horas_en_orden.reverse()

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