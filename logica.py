from scheduler import huecos_libres, repartir_huecos

ASIGNATURAS = [
    "Matemáticas", "Lengua Castellana", "Inglés",
    "Historia / Geografía", "Biología", "FyQ",
    "Filosofía", "Tecnología", "Economía",
    "Francés", "Arte / Plástica", "Otra"
]

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

HORAS = [f"{h:02d}:00" for h in range(7, 23)]

DIAS_COLE          = DIAS[:5]
HORA_FIN_ESTUDIO   = "21:00"
HORA_INICIO_FINDE  = "09:00"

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





DESCANSO_MIN = {"cortas": 5, "normal": 10, "largas": 15}
DURACION_POR_METODO = {"cortas": 25, "normal": 50, "largas": 75}
def generar_horario_v2(asignaturas, horas_max, metodo, momento, bloqueados, cole_salida="15:00"):
    duracion = DURACION_POR_METODO.get(metodo, 50)
    descanso = DESCANSO_MIN.get(metodo, 10)
    sesiones_por_dia = max(1, int(horas_max * 60 / duracion))
    semana = {}
    indice_asig = 0

    for dia in DIAS:
        if dia in DIAS_COLE:
            desde = cole_salida
        else:
            desde = HORA_INICIO_FINDE

        huecos = huecos_libres(dia, bloqueados, desde, HORA_FIN_ESTUDIO)
        if momento == "tarde":
            huecos.reverse()

        restantes = sesiones_por_dia
        sesiones_dia = []

        for inicio_hueco, fin_hueco in huecos:
            if restantes <= 0:
                break
            sesiones = repartir_huecos(inicio_hueco, fin_hueco, duracion, descanso, restantes)
            for s in sesiones:
                s["asig"] = asignaturas[indice_asig % len(asignaturas)]
                s["color"] = COLORES[indice_asig % len(COLORES)]
                indice_asig += 1
            sesiones_dia.extend(sesiones)
            restantes -= len(sesiones)

        semana[dia] = sorted(sesiones_dia, key=lambda s: s["inicio"])

    return semana


