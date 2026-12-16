from scheduler import repartir_huecos, huecos_libres
from logica import generar_horario_v2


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

def test_huecos_libres_dia_vacio():
    assert huecos_libres("Lunes", set(), "15:00") == [("15:00", "21:00")]

def test_huecos_libres_bloqueo_en_medio():
    assert huecos_libres("Lunes", {"Lunes|17:00", "Lunes|18:00"}, "15:00") == [("15:00", "17:00"), ("19:00", "21:00")]

def test_huecos_libres_bloqueo_al_inicio():
    assert huecos_libres("Lunes", {"Lunes|15:00"}, "15:00") == [("16:00", "21:00")]

def test_huecos_libres_todo_ocupado():
    assert huecos_libres("Lunes", {f"Lunes|{h:02d}:00" for h in range(15, 21)}, "15:00") == []

def test_huecos_libres_ignora_otros_dias():
    assert huecos_libres("Lunes", {"Martes|15:00"}, "15:00") == [("15:00", "21:00")]

def test_huecos_libres_desde_igual_hasta():
    assert huecos_libres("Lunes", set(), "21:00") == []

