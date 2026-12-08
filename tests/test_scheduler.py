from scheduler import repartir_huecos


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
