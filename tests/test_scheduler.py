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

def test_v2_respeta_horas_max():
    semana = generar_horario(["Matemáticas"], 1, "normal", "indiferente", set(), "15:00")
    assert [len(sesiones) for sesiones in semana.values()] == [1] * 7

def test_v2_sesiones_dentro_de_la_ventana_y_sin_pisar_bloqueos():
    bloqueados = {"Lunes|17:00", "Lunes|18:00"}
    semana = generar_horario_v2(["Inglés"], 3, "normal", "indiferente", bloqueados, "18:00")
    assert len(semana["Lunes"]) == 4
    for s in semana["Lunes"]:
        assert "15:00" <= s["inicio"] and s["fin"] <= "21:00"
        assert s["fin"] <= "17:00" or s["inicio"] >= "19:00"

def test_v2_dia_sin_huecos_queda_vacio():
    semana = generar_horario_v2(["Inglés"], 2, "normal", "indiferente", set(), "21:00")
    assert semana["Lunes"] == []
    assert semana["Sábado"] != []