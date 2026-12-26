import itertools
import random

import pytest

from scheduler import contar_sesiones, intercalar, repartir_asignaturas


def repeticiones(lista):
    """Cuántas veces aparece la misma asignatura dos veces seguidas."""
    return sum(1 for a, b in zip(lista, lista[1:]) if a == b)


def minimo_de_repeticiones(cupos):
    """Lo mínimo que se puede repetir: 0, salvo que una asignatura tenga más de la mitad."""
    cupos = [c for c in cupos.values() if c > 0]
    total, mayor = sum(cupos), max(cupos, default=0)
    if 2 * mayor <= total + 1:
        return 0
    return mayor - (total - mayor + 1)       # tandas de la dominante: una más que las demás


# ── contar_sesiones ────────────────────────────────────────────────────────

def test_contar_ejemplo_de_la_base():
    # 16/3 = 5.33 -> 5; 8/3 = 2.67 -> 2; la que sobra va a quien tiene mayor decimal (Inglés)
    assert contar_sesiones({"Mates": 2, "Inglés": 1}, 8) == {"Mates": 5, "Inglés": 3}


def test_contar_ejemplo_de_decisions():
    # 14 huecos, Mates prioritaria (peso 2): 9 y 5
    assert contar_sesiones({"Mates": 2, "Otra": 1}, 14) == {"Mates": 9, "Otra": 5}


def test_contar_mantiene_las_claves_y_su_orden():
    pesos = {"Z": 1, "A": 2, "M": 1}
    assert list(contar_sesiones(pesos, 9)) == ["Z", "A", "M"]


def test_contar_empate_de_decimales_gana_el_mayor_peso():
    # cuotas 2.5 y 7.5: mismo decimal, la sesión que sobra es para B (peso 3)
    assert contar_sesiones({"A": 1, "B": 3}, 10) == {"A": 2, "B": 8}


def test_contar_empate_total_gana_la_primera_del_formulario():
    assert contar_sesiones({"A": 1, "B": 1}, 3) == {"A": 2, "B": 1}
    assert contar_sesiones({"X": 1, "Y": 1, "Z": 1}, 7) == {"X": 3, "Y": 2, "Z": 2}


def test_contar_minimo_una_sesion_si_hay_para_todas():
    # cuotas 2.94, 0.03, 0.03: sin la regla del mínimo B y C se quedarían en 0
    assert contar_sesiones({"A": 100, "B": 1, "C": 1}, 3) == {"A": 1, "B": 1, "C": 1}


def test_contar_el_minimo_se_quita_a_la_que_mas_tiene():
    # cuotas 2.75, 2.2 y 0.05 -> 3, 2, 0. C necesita una: se la da A (3), no B (2)
    assert contar_sesiones({"A": 50, "B": 40, "C": 1}, 5) == {"A": 2, "B": 2, "C": 1}


def test_contar_sin_minimo_si_no_hay_sesiones_para_todas():
    # 2 sesiones para 3 asignaturas: las dos primeras (empate), la tercera se queda sin
    assert contar_sesiones({"A": 1, "B": 1, "C": 1}, 2) == {"A": 1, "B": 1, "C": 0}


def test_contar_cero_sesiones():
    assert contar_sesiones({"A": 1, "B": 2}, 0) == {"A": 0, "B": 0}


def test_contar_pesos_decimales_no_se_equivocan_por_el_float():
    assert contar_sesiones({"A": 0.1, "B": 0.2}, 3) == {"A": 1, "B": 2}


@pytest.mark.parametrize("pesos, n, esperado", [
    # cuotas 1.5 y 4.5: empate de decimales, gana el mayor peso (B).
    # Con float, 6 * 0.1 / 0.4 y 6 * 0.3 / 0.4 no dan exactamente 1.5 y 4.5, el empate se rompe
    # al azar y A se llevaría la sesión que sobra.
    ({"A": 0.1, "B": 0.3}, 6, {"A": 1, "B": 5}),
    ({"A": 0.3, "B": 0.1}, 6, {"A": 5, "B": 1}),
    ({"A": 0.1, "B": 0.7}, 12, {"A": 1, "B": 11}),
])
def test_contar_empate_con_pesos_decimales(pesos, n, esperado):
    assert contar_sesiones(pesos, n) == esperado


def test_contar_no_modifica_la_entrada():
    pesos = {"A": 2, "B": 1}
    contar_sesiones(pesos, 8)
    assert pesos == {"A": 2, "B": 1}


def test_contar_propiedades_con_entradas_aleatorias():
    azar = random.Random(1234)
    for _ in range(500):
        k = azar.randint(1, 8)
        pesos = {f"a{i}": azar.choice([1, 2, 3]) for i in range(k)}
        n = azar.randint(0, 40)
        cupos = contar_sesiones(pesos, n)
        assert list(cupos) == list(pesos)
        assert sum(cupos.values()) == n
        assert all(c >= 0 for c in cupos.values())
        if n >= k:
            assert all(c >= 1 for c in cupos.values()), (pesos, n, cupos)


def test_contar_prioritaria_nunca_tiene_menos_que_una_normal():
    azar = random.Random(99)
    for _ in range(300):
        k = azar.randint(2, 8)
        pesos = {f"a{i}": azar.choice([1, 2]) for i in range(k)}
        n = azar.randint(k, 40)
        cupos = contar_sesiones(pesos, n)
        for a, b in itertools.permutations(pesos, 2):
            if pesos[a] > pesos[b]:
                assert cupos[a] >= cupos[b], (pesos, n, cupos)


# ── intercalar ─────────────────────────────────────────────────────────────

def test_intercalar_vacio_y_ceros():
    assert intercalar({}) == []
    assert intercalar({"A": 0, "B": 0}) == []


def test_intercalar_una_sola_asignatura_repite_porque_no_hay_otra():
    assert intercalar({"A": 3}) == ["A", "A", "A"]


def test_intercalar_ignora_las_que_tienen_cero():
    assert intercalar({"A": 1, "B": 0, "C": 1}) == ["A", "C"]


def test_intercalar_alterna():
    assert intercalar({"A": 3, "B": 3}) == ["A", "B", "A", "B", "A", "B"]


def test_intercalar_es_determinista_y_el_empate_lo_decide_el_orden():
    assert intercalar({"A": 2, "B": 2}) == ["A", "B", "A", "B"]
    assert intercalar({"B": 2, "A": 2}) == ["B", "A", "B", "A"]
    cupos = {"A": 4, "B": 3, "C": 2, "D": 1}
    assert intercalar(cupos) == intercalar(dict(cupos))


def test_intercalar_reparte_la_minoritaria_por_el_medio():
    # no al final: A B A B C A B A B
    assert intercalar({"A": 4, "B": 4, "C": 1}).index("C") == 4


def test_intercalar_evita_repetir_cuando_hay_alternativa():
    # A A B C A sería válido en conteo pero repite sin necesidad
    assert intercalar({"A": 3, "B": 1, "C": 1}) == ["A", "B", "A", "C", "A"]


def test_intercalar_dominante_reparte_las_repeticiones_inevitables():
    # 5 de 6: hay que repetir, pero B queda en el centro y no pegada a un extremo
    assert intercalar({"A": 5, "B": 1}) == ["A", "A", "A", "B", "A", "A"]


def test_intercalar_dominante_tandas_parejas():
    # 8 A y 2 separadoras -> 3 tandas: 3, 3 y 2 (no 4, 2 y 2)
    r = intercalar({"A": 8, "B": 1, "C": 1})
    tandas = [len(t) for t in "".join(x if x == "A" else "|" for x in r).split("|")]
    assert tandas == [3, 3, 2]
    assert [x for x in r if x != "A"] == ["B", "C"]


def test_intercalar_no_modifica_la_entrada():
    cupos = {"A": 3, "B": 2}
    intercalar(cupos)
    assert cupos == {"A": 3, "B": 2}


def test_intercalar_rechaza_cupos_negativos():
    with pytest.raises(ValueError):
        intercalar({"A": -1, "B": 2})


def test_intercalar_exhaustivo_con_cupos_pequenos():
    """Todas las combinaciones de hasta 4 asignaturas con 0-6 sesiones cada una."""
    nombres = ["A", "B", "C", "D"]
    for k in range(1, 5):
        for cuentas in itertools.product(range(7), repeat=k):
            cupos = dict(zip(nombres, cuentas))
            r = intercalar(cupos)
            assert len(r) == sum(cuentas), cupos
            assert {a: r.count(a) for a in cupos if cupos[a]} == {a: c for a, c in cupos.items() if c}, cupos
            assert repeticiones(r) == minimo_de_repeticiones(cupos), (cupos, r)
            assert r == intercalar(cupos), cupos


def test_intercalar_cupos_grandes():
    azar = random.Random(7)
    for _ in range(200):
        cupos = {f"a{i}": azar.randint(0, 25) for i in range(azar.randint(1, 12))}
        r = intercalar(cupos)
        assert len(r) == sum(cupos.values())
        assert repeticiones(r) == minimo_de_repeticiones(cupos), cupos


# ── repartir_asignaturas ───────────────────────────────────────────────────

def test_repartir_longitud_y_cuentas():
    r = repartir_asignaturas({"Mates": 2, "Inglés": 1, "FyQ": 1}, 12)
    assert len(r) == 12
    assert {a: r.count(a) for a in set(r)} == contar_sesiones({"Mates": 2, "Inglés": 1, "FyQ": 1}, 12)


def test_repartir_ejemplo_de_la_base():
    r = repartir_asignaturas({"Mates": 2, "Inglés": 1}, 8)
    assert r.count("Mates") == 5 and r.count("Inglés") == 3
    # 5 de 8 es más de la mitad: una repetición es inevitable, y solo una
    assert repeticiones(r) == 1


def test_repartir_sin_repeticiones_cuando_se_puede():
    r = repartir_asignaturas({"Mates": 2, "Inglés": 1, "FyQ": 1, "Bio": 1}, 14)
    assert repeticiones(r) == 0


def test_repartir_cero_sesiones_devuelve_lista_vacia():
    assert repartir_asignaturas({"A": 1}, 0) == []
    assert repartir_asignaturas({}, 0) == []


def test_repartir_una_asignatura():
    assert repartir_asignaturas({"A": 1}, 3) == ["A", "A", "A"]


@pytest.mark.parametrize("pesos, n", [
    ({"A": 1}, -1),             # n negativo
    ({"A": 0}, 3),              # peso cero
    ({"A": -2, "B": 1}, 3),     # peso negativo
    ({"A": 1, "B": 0}, 0),      # peso inválido aunque n sea 0
    ({}, 3),                    # nada que repartir
])
def test_repartir_entradas_invalidas(pesos, n):
    with pytest.raises(ValueError):
        repartir_asignaturas(pesos, n)


@pytest.mark.parametrize("pesos, n", [({"A": 0}, 3), ({}, 3), ({"A": 1}, -1)])
def test_contar_tambien_valida(pesos, n):
    with pytest.raises(ValueError):
        contar_sesiones(pesos, n)


def test_repartir_aleatorio_de_punta_a_punta():
    azar = random.Random(2026)
    for _ in range(300):
        k = azar.randint(1, 8)
        pesos = {f"a{i}": azar.choice([1, 2]) for i in range(k)}
        n = azar.randint(0, 35)
        r = repartir_asignaturas(pesos, n)
        cupos = contar_sesiones(pesos, n)
        assert len(r) == n
        assert {a: r.count(a) for a in pesos} == cupos
        assert repeticiones(r) == minimo_de_repeticiones(cupos), (pesos, n, r)
