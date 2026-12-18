import pytest

from app import app

VALIDO = {
    "nombre": "Ana",
    "horas_max": "2",
    "metodo": "normal",
    "momento": "indiferente",
    "cole_salida": "15:00",
    "asignaturas": ["Inglés", "Biología"],
}


@pytest.fixture
def client():
    return app.test_client()


def test_resultado_valido(client):
    r = client.post("/resultado", data=VALIDO)
    assert r.status_code == 200


def test_resultado_con_valores_por_defecto(client):
    """Si solo llegan las asignaturas, se usan los valores por defecto de siempre."""
    r = client.post("/resultado", data={"asignaturas": ["Inglés"]})
    assert r.status_code == 200


@pytest.mark.parametrize("horas_max", ["abc", "", "nan", "inf", "0", "-1", "25"])
def test_horas_max_invalidas(client, horas_max):
    r = client.post("/resultado", data={**VALIDO, "horas_max": horas_max})
    assert r.status_code == 400
    assert "horas máximas" in r.get_data(as_text=True)


def test_sin_asignaturas(client):
    r = client.post("/resultado", data={**VALIDO, "asignaturas": []})
    assert r.status_code == 400
    assert "al menos una asignatura" in r.get_data(as_text=True)


def test_asignatura_desconocida(client):
    r = client.post("/resultado", data={**VALIDO, "asignaturas": ["Inventada"]})
    assert r.status_code == 400


@pytest.mark.parametrize("campo, valor", [
    ("metodo", "rapido"),
    ("momento", "mañana"),   # el valor correcto es "manana"
    ("cole_salida", "zzz"),
])
def test_valores_fuera_de_lista(client, campo, valor):
    r = client.post("/resultado", data={**VALIDO, campo: valor})
    assert r.status_code == 400


def test_error_conserva_el_formulario(client):
    r = client.post("/resultado", data={**VALIDO, "horas_max": "abc"})
    html = r.get_data(as_text=True)
    assert 'value="Ana"' in html
