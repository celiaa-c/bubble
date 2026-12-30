import re

import pytest

from app import app
from logica import DIAS

DATOS = {
    "nombre": "Ana",
    "horas_max": "2",
    "metodo": "normal",
    "momento": "indiferente",
    "cole_salida": "15:00",
    "asignaturas": ["Inglés", "Biología", "FyQ"],
}


@pytest.fixture
def client():
    return app.test_client()


def html_resultado(client, **cambios):
    r = client.post("/resultado", data={**DATOS, **cambios})
    assert r.status_code == 200
    return r.get_data(as_text=True)


def test_resultado_tiene_una_columna_por_dia(client):
    html = html_resultado(client)
    assert html.count('class="dia"') == 7
    for dia in DIAS:
        assert f"<h3>{dia}</h3>" in html


def test_resultado_totales_cuadran_con_las_sesiones(client):
    html = html_resultado(client)
    sesiones = re.findall(r'<span class="horas">(\d\d:\d\d)–(\d\d:\d\d)</span>', html)
    minutos = sum(int(f[:2]) * 60 + int(f[3:]) - int(i[:2]) * 60 - int(i[3:]) for i, f in sesiones)
    assert f"esta semana:</strong> {len(sesiones)}" in html
    assert f"(aprox. {round(minutos / 60, 1)} h en total)" in html


@pytest.mark.parametrize("metodo, duracion", [("cortas", 25), ("normal", 50), ("largas", 75)])
def test_resultado_muestra_la_duracion_del_metodo(client, metodo, duracion):
    html = html_resultado(client, metodo=metodo)
    assert f"{duracion} minutos" in html


def test_resultado_no_pisa_las_horas_ocupadas(client):
    html = html_resultado(client, bloqueado=["Lunes|15:00", "Lunes|16:00"])
    lunes = re.search(r'<h3>Lunes</h3>(.*?)<h3>Martes</h3>', html, re.S).group(1)
    inicios = re.findall(r'<span class="horas">(\d\d:\d\d)–', lunes)
    assert inicios and all(i >= "17:00" for i in inicios)


def test_formulario_ofrece_las_duraciones_reales(client):
    html = client.get("/cuestionario").get_data(as_text=True)
    for etiqueta in ("cortas (25 min)", "normales (50 min)", "largas (75 min)"):
        assert etiqueta in html


# ── Asignaturas prioritarias ───────────────────────────────────────────────

def test_formulario_tiene_un_boton_de_prioridad_por_asignatura(client):
    html = client.get("/cuestionario").get_data(as_text=True)
    assert html.count('name="prioritarias" id=') == html.count('name="asignaturas" id=') == 12


def test_paso2_arrastra_las_prioritarias_elegidas(client):
    r = client.post("/paso2", data={**DATOS, "prioritarias": ["FyQ", "Economía"]})
    html = r.get_data(as_text=True)
    assert 'name="prioritarias" value="FyQ"' in html
    assert 'name="prioritarias" value="Economía"' not in html      # no estaba elegida


def test_paso2_con_error_conserva_las_prioritarias(client):
    datos = {**DATOS, "prioritarias": ["FyQ"], "metodo": ""}
    html = client.post("/paso2", data=datos).get_data(as_text=True)
    estrella = re.search(r'<input[^>]*name="prioritarias"[^>]*value="FyQ"[^>]*>', html).group(0)
    assert "checked" in estrella


def test_resultado_da_mas_sesiones_a_la_prioritaria(client):
    html = html_resultado(client, prioritarias=["FyQ"])
    asigs = re.findall(r'<span class="asig">(.*?)</span>', html)
    assert asigs.count("★ FyQ") > asigs.count("Inglés")
    assert "Prioritarias:</strong> ★ FyQ" in html


def test_resultado_avisa_de_las_asignaturas_sin_hueco(client):
    horas = [f"{h:02d}:00" for h in range(7, 23)]
    # Todo ocupado salvo una hora el lunes: solo cabe una sesión
    ocupado = [f"{d}|{h}" for d in DIAS for h in horas if (d, h) != ("Lunes", "15:00")]
    html = html_resultado(client, bloqueado=ocupado)
    assert "Sin hueco esta semana:</strong> Biología, FyQ" in html
