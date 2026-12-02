import pytest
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

def test_repartir_huecos_1():
    """ para casos con huecos tres sesiones bien entre 17:00 y 19:30"""
    assert repartir_huecos("17:00", "19:30", 40, 10, 10) == [
        {"inicio": "17:00", "fin": "17:40"},
        {"inicio": "17:50", "fin": "18:30"},
        {"inicio": "18:40", "fin": "19:20"},
    ]

def test_repartir_huecos_2():
    """ para casos que respetan el limite justo"""
    assert len(repartir_huecos("17:00", "19:30", 40, 10, 2)) == 2

def test_repartir_huecos_3():
    """ para casos que es insuficiente"""
    assert repartir_huecos("17:00", "17:30", 40, 10, 5) == []











