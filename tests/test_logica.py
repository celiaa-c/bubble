from logica import generar_horario_v2, DIAS, DIAS_COLE, HORA_FIN_ESTUDIO, HORA_INICIO_FINDE
from scheduler import a_min
from collections import Counter

def comprobar_sesiones(sesiones, dia, bloqueados, desde):
    """Reglas que TODA sesión de ese día debe cumplir, sea cual sea la duración."""
    for s in sesiones:
        assert s["inicio"] < s["fin"]
        assert s["inicio"] >= desde                      # no antes de que termine el cole
        assert s["fin"] <= HORA_FIN_ESTUDIO              # no pasa de la hora límite
        for celda in bloqueados:                         # no pisa ninguna hora ocupada
            d, hora = celda.split("|")
            if d == dia:
                ini_celda = a_min(hora)
                assert a_min(s["fin"]) <= ini_celda or a_min(s["inicio"]) >= ini_celda + 60
    for a, b in zip(sesiones, sesiones[1:]):             # ordenadas y sin solaparse
        assert a["fin"] <= b["inicio"]


def test_v2_respeta_horas_max_por_dia():
    # 1 h máx. con "normal" (50 min) -> int(60 / 50) = 1 sesión al día
    semana = generar_horario_v2(["Matemáticas"], 1, "normal", "indiferente", set(), "15:00")
    assert [len(sesiones) for sesiones in semana.values()] == [1] * 7


def test_v2_sesiones_dentro_de_la_ventana_y_sin_pisar_bloqueos():
    bloqueados = {"Lunes|17:00", "Lunes|18:00"}
    for metodo in ("cortas", "normal", "largas"):        # que no dependa de las duraciones
        semana = generar_horario_v2(["Inglés"], 3, metodo, "indiferente", bloqueados, "15:00")
        assert semana["Lunes"] != []
        comprobar_sesiones(semana["Lunes"], "Lunes", bloqueados, "15:00")


def test_v2_dia_sin_huecos_queda_vacio():
    semana = generar_horario_v2(["Inglés"], 2, "normal", "indiferente", set(), "21:00")
    assert list(semana) == DIAS                          # siempre los 7 días, en orden
    for dia in DIAS_COLE:
        assert semana[dia] == []                         # cole hasta las 21:00: nada entre semana
    for dia in ("Sábado", "Domingo"):
        assert semana[dia] != []
        comprobar_sesiones(semana[dia], dia, set(), HORA_INICIO_FINDE)

def sesiones_de_la_semana(semana):
    return [s for dia in DIAS for s in semana[dia]]


def test_v2_cada_sesion_tiene_asignatura_de_la_lista_y_un_color_por_asignatura():
    asignaturas = ["Inglés", "Biología", "FyQ"]
    semana = generar_horario_v2(asignaturas, 2, "normal", "indiferente", set(), "15:00")
    color_de = {}
    for s in sesiones_de_la_semana(semana):
        assert s["asig"] in asignaturas
        assert color_de.setdefault(s["asig"], s["color"]) == s["color"]   # misma asignatura, mismo color
    assert len(set(color_de.values())) == len(color_de)                    # distintas asignaturas, distinto color


def test_v2_sin_prioritarias_reparte_parejo():
    semana = generar_horario_v2(["Inglés", "Biología", "FyQ"], 2, "normal", "indiferente", set(), "15:00")
    veces = Counter(s["asig"] for s in sesiones_de_la_semana(semana))
    assert max(veces.values()) - min(veces.values()) <= 1


def test_v2_la_prioritaria_recibe_mas_sesiones():
    semana = generar_horario_v2(["Mates", "Inglés"], 2, "normal", "indiferente", set(), "15:00",
                                prioritarias=["Mates"])
    veces = Counter(s["asig"] for s in sesiones_de_la_semana(semana))
    assert veces["Mates"] > veces["Inglés"] >= 1


def test_v2_no_repite_asignatura_seguida_en_la_semana():
    semana = generar_horario_v2(["Inglés", "Biología", "FyQ"], 2, "normal", "indiferente", set(), "15:00",
                                prioritarias=["FyQ"])
    orden = [s["asig"] for s in sesiones_de_la_semana(semana)]
    assert all(a != b for a, b in zip(orden, orden[1:]))


def test_v2_prioritaria_que_no_esta_en_la_lista_se_ignora():
    semana = generar_horario_v2(["Inglés"], 2, "normal", "indiferente", set(), "15:00", prioritarias=["Mates"])
    assert {s["asig"] for s in sesiones_de_la_semana(semana)} == {"Inglés"}


def test_v2_menos_sesiones_que_asignaturas_no_rompe():
    # 1 h máx. con "normal" -> 1 sesión al día = 7 sesiones para 10 asignaturas
    asignaturas = [f"A{i}" for i in range(10)]
    semana = generar_horario_v2(asignaturas, 1, "normal", "indiferente", set(), "15:00")
    sesiones = sesiones_de_la_semana(semana)
    assert len(sesiones) == 7
    assert all(s["asig"] in asignaturas for s in sesiones)