from fractions import Fraction


import math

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


def huecos_libres(dia, bloqueados, desde, hasta: str = "21:00"):
    """Devuelve los intervalos libres de un día, como lista de (inicio, fin)."""
    libres = []
    hueco_inicio = None

    for t in range(a_min(desde), a_min(hasta), 60):
        celda = f"{dia}|{a_horas(t)}"
        if celda not in bloqueados:
            if hueco_inicio is None:
                hueco_inicio = t
        elif hueco_inicio is not None:
            libres.append((a_horas(hueco_inicio), a_horas(t)))
            hueco_inicio = None

    if hueco_inicio is not None:
        libres.append((a_horas(hueco_inicio), hasta))

    return libres

# Pega estas funciones en scheduler.py (y añade `import math` arriba si no está).
# Las escribes tú. Cada una tiene su paso a paso y su "hecho cuando".
#
# Idea general:  pesos {"Mates": 2, "Inglés": 1}  --contar_sesiones-->  {"Mates": 5, "Inglés": 3}
#                --intercalar-->  ["Mates", "Inglés", "Mates", ...]   (lista de n elementos)


def contar_sesiones(pesos, n):
    """Cuántas sesiones le toca a cada asignatura.

    pesos: dict {asignatura: peso}, pesos > 0, el orden del dict es el del formulario.
    n: total de sesiones de la semana.
    Devuelve: dict {asignatura: sesiones} con la misma clave y suma == n.

    Pasos (método del mayor resto):
      1. cuota de cada asignatura = n * su peso / suma de pesos  (con decimales)
      2. cada una recibe int(cuota) sesiones (la parte entera)
      3. quedan n - (suma de enteros) sesiones: dáselas de una en una a quien tenga
         el mayor decimal. Empate de decimales -> mayor peso; si sigue el empate -> primero del formulario.
      4. mínimo 1 sesión por asignatura SI n >= nº de asignaturas:
         si alguna se quedó en 0, quítale una a la que más tiene y dásela.
    Cuidado: compara decimales con round(x, 9), los float engañan (0.1 + 0.2 != 0.3).
    """
    if not pesos:
        return {}
    if n < 0 or any(p <= 0 for p in pesos.values()):
        raise ValueError("n no puede ser negativo y todos los pesos deben ser > 0")

    nombres = list(pesos)
    valores = [pesos[a] for a in nombres]
    total_pesos = sum(valores)


    cuotas = [round(n * p / total_pesos, 9) for p in valores]
    sesiones = [int(c) for c in cuotas]
    decimales = [round(c - int(c), 9) for c in cuotas]


    restantes = n - sum(sesiones)
    orden = sorted(
        range(len(nombres)),
        key=lambda i: (-decimales[i], -round(valores[i], 9), i),
    )
    for i in orden[:restantes]:
        sesiones[i] += 1


    if n >= len(nombres):
        for i in range(len(nombres)):
            if sesiones[i] == 0:
                donante = max(range(len(nombres)), key=lambda j: sesiones[j])
                sesiones[donante] -= 1
                sesiones[i] += 1

    return dict(zip(nombres, sesiones))


def intercalar(plazas, sesiones=None):
    """Ordena las sesiones para que no salgan dos iguales seguidas y se repartan parejo.

    cupos: dict {asignatura: sesiones}.
    Devuelve: lista de longitud sum(cupos.values()), con cada asignatura tantas veces como diga cupos.

    Pistas (no te doy el algoritmo, piénsalo tú):
      - en cada hueco, ¿qué asignatura conviene colocar? ¿la que tiene más sesiones por colocar?
      - ¿qué pasa si esa es justo la que acabas de poner?
      - ¿y si es la única que queda? (a veces es inevitable repetir)
      - hazlo determinista: ante un empate, el orden del dict decide.
    """

    restantes = {sesiones in plazas.items() if sesiones > 0}
    total = sum(restantes.values())
    raise NotImplementedError


def repartir_asignaturas(pesos, n):
    """Une las dos anteriores y valida la entrada.

    Errores (ValueError): n < 0, algún peso <= 0, n > 0 y pesos vacío.
    n == 0 devuelve [].
    """
    raise NotImplementedError


# ── Reparto de asignaturas ──────────────────────────────────────────────────
# pesos {"Mates": 2, "Inglés": 1} --contar_sesiones--> {"Mates": 5, "Inglés": 3}
#                                 --intercalar-->      ["Mates", "Inglés", "Mates", ...]

def _validar_reparto(pesos, n):
    """Comprueba la entrada de contar_sesiones y repartir_asignaturas (ValueError si no vale)."""
    if n < 0:
        raise ValueError("n no puede ser negativo")
    for asignatura, peso in pesos.items():
        if peso <= 0:
            raise ValueError(f"el peso de {asignatura!r} debe ser mayor que 0")
    if n > 0 and not pesos:
        raise ValueError("no hay asignaturas que repartir")


def contar_sesiones(pesos, n):
    """Cuántas sesiones le toca a cada asignatura (método del mayor resto).

    pesos: dict {asignatura: peso}, pesos > 0; el orden del dict es el del formulario.
    n: total de sesiones de la semana.
    Devuelve: dict {asignatura: sesiones} con las mismas claves y suma == n.

    Desempates: mayor decimal, luego mayor peso, luego la primera del formulario.
    Si n >= nº de asignaturas, todas tienen al menos 1 sesión.
    """
    _validar_reparto(pesos, n)
    nombres = list(pesos)
    if not nombres:
        return {}

    # Fraction hace las cuentas exactas: con float, 3 * 0.1 / (0.1 + 0.2) no da 1.
    # str(peso) evita arrastrar el error binario de 0.1 (Fraction(0.1) != 1/10).
    p = {a: Fraction(str(pesos[a])) for a in nombres}
    suma = sum(p.values())
    cuota = {a: n * p[a] / suma for a in nombres}          # con decimales
    cupos = {a: int(cuota[a]) for a in nombres}            # parte entera

    # Las que faltan por repartir van, de una en una, a quien tenga mayor decimal.
    # Siempre faltan menos que asignaturas, así que basta una pasada.
    faltan = n - sum(cupos.values())
    orden = sorted(
        range(len(nombres)),
        key=lambda i: (-(cuota[nombres[i]] - cupos[nombres[i]]), -p[nombres[i]], i),
    )
    for i in orden[:faltan]:
        cupos[nombres[i]] += 1

    # Mínimo 1 sesión por asignatura si hay sesiones de sobra para todas.
    if n >= len(nombres):
        posicion = {a: i for i, a in enumerate(nombres)}
        for a in nombres:
            if cupos[a] == 0:
                # Se la quita a la que más tiene; si empatan, a la de menor peso, y luego a la última.
                donante = max(nombres, key=lambda x: (cupos[x], -p[x], posicion[x]))
                cupos[donante] -= 1
                cupos[a] += 1
    return cupos


def _se_puede_seguir(restantes, elegida):
    """¿Quedan sesiones que se puedan ordenar sin repetir 'elegida' justo después?"""
    quedan = sum(restantes.values()) - 1
    if quedan == 0:
        return True
    mayor_cupo = max(c - (1 if a == elegida else 0) for a, c in restantes.items())
    if 2 * mayor_cupo > quedan + 1:
        return False
    # Si la mayoría tiene que ocupar los huecos 1, 3, 5... debe empezar la siguiente.
    if 2 * mayor_cupo == quedan + 1 and restantes[elegida] - 1 == mayor_cupo:
        return False
    return True


def intercalar(cupos):
    """Ordena las sesiones: sin dos iguales seguidas (si se puede) y repartidas parejo.

    cupos: dict {asignatura: sesiones}.
    Devuelve: lista de longitud sum(cupos.values()), con cada asignatura tantas veces como diga cupos.

    Si una asignatura tiene más de la mitad (redondeando hacia arriba) repetir es inevitable;
    en ese caso se hace el mínimo de repeticiones posible, repartidas entre las demás.
    Determinista: ante un empate decide el orden del dict.
    """
    if any(c < 0 for c in cupos.values()):
        raise ValueError("los cupos no pueden ser negativos")
    restantes = {a: c for a, c in cupos.items() if c > 0}
    total = sum(restantes.values())
    if total == 0:
        return []

    mayor = max(restantes, key=lambda a: restantes[a])      # a igualdad, la primera
    if 2 * restantes[mayor] > total + 1:
        # Repetir es inevitable: las demás hacen de separadores y la dominante
        # se divide en tandas lo más parejas posible (una antes, entre y después de ellas).
        otras = intercalar({a: c for a, c in restantes.items() if a != mayor})
        tandas, sobran = divmod(restantes[mayor], len(otras) + 1)
        resultado = []
        for i in range(len(otras) + 1):
            resultado += [mayor] * (tandas + (1 if i < sobran else 0))
            if i < len(otras):
                resultado.append(otras[i])
        return resultado

    # Caso normal: se reparte con "crédito" (una asignatura con más sesiones acumula
    # crédito más rápido y sale más a menudo), sin repetir la anterior ni dejar un estado
    # del que ya no se pueda salir sin repetir.
    credito = {a: 0 for a in restantes}
    anterior = None
    resultado = []
    for _ in range(total):
        for a in restantes:
            if restantes[a] > 0:
                credito[a] += cupos[a]
        candidatas = sorted(
            (a for a in restantes if restantes[a] > 0 and a != anterior),
            key=lambda a: -credito[a],                      # sorted es estable: empate -> orden del dict
        )
        for elegida in candidatas:
            if _se_puede_seguir(restantes, elegida):
                break
        else:
            raise AssertionError("estado imposible: no hay asignatura que se pueda colocar")
        resultado.append(elegida)
        restantes[elegida] -= 1
        credito[elegida] -= total
        anterior = elegida
    return resultado


def repartir_asignaturas(pesos, n):
    """Lista de n asignaturas: cuántas veces sale cada una (contar_sesiones) y en qué orden (intercalar).

    Errores (ValueError): n < 0, algún peso <= 0, n > 0 y pesos vacío.
    n == 0 devuelve [].
    """
    _validar_reparto(pesos, n)
    if n == 0:
        return []
    return intercalar(contar_sesiones(pesos, n))
