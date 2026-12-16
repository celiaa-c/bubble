from logica import generar_horario_v2, DIAS, DIAS_COLE, HORA_FIN_ESTUDIO, HORA_INICIO_FINDE
from scheduler import a_min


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