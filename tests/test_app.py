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
