def a_min(hora:str): #debe de devolver un int (2,4,5, 1232213423 lo que sea)
    """ convierte formato HH:MM a minutos para facilitar el cálculo y la creación de horarios personalizacos"""
    h, m = hora.split(":")  #ahora se eliminan los dos puntos devuelve una lista
    h = int(h)
    m = int(m)
    total_minutos = h*60 + m
    return total_minutos

def a_horas(total_minutos) -> str: #debe de devolver un str (14:30)
    h = int(total_minutos // 60)
    m = int(total_minutos % 60)
    return str(f"{h:02d}:{m:02d}")

def repartir_huecos(inicio, fin, sesion, descanso, max_sesiones):
    sesiones = []
    t = a_min(inicio)
    limite =a_min(fin)

    while t + sesion <= limite and len(sesiones) < max_sesiones:
        sesiones.append({"inicio": a_horas(t), "fin": a_horas(t + sesion)})
        t += sesion + descanso

    return sesiones


def huecos_libres(dia, bloqueados, desde, hasta: str = "21:00"):
    """Devuelve los intervalos libres de un día, como lista de (inicio, fin)."""
    libres = []
    hueco_inicio = None

    for t in range(a_min(desde), a_min(hasta), 60):
        celda = f"{dia}|{a_horas(t)}"
        if celda not in bloqueados:
            if hueco_inicio is None:
                hueco_inicio = t
        elif hueco_inicio is not None:
            libres.append((a_horas(hueco_inicio), a_horas(t)))
            hueco_inicio = None

    if hueco_inicio is not None:
        libres.append((a_horas(hueco_inicio), hasta))

    return libres