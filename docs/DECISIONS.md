# Decisiones

Registro corto de decisiones. Formato: fecha, decisión, motivo.
Donde el motivo no está documentado, aparece como **por confirmar** (lo completa Celia; no se infiere).

## 2026-12-08: tests en `tests/` y `pytest` solo como dependencia de desarrollo
- **Decisión:** los tests viven en `tests/test_*.py`, `pytest.ini` define `pythonpath = .` y `testpaths = tests`,
  y `pytest` se instala desde `requirements-dev.txt`, no desde `requirements.txt`.
- **Motivo:** `scheduler.py` hacía `import pytest` en el código de la app, y `pytest` a secas no encontraba los tests.
  Así el servidor no instala `pytest` y los tests se descubren solos.

## Decisiones ya tomadas en el código (motivo por confirmar)
- **Sin base de datos** en el MVP; los datos pasan entre pasos con campos de formulario.
  Motivo: por confirmar. Cambiará al llegar los perfiles.
- **Lógica de horarios separada de las rutas** (`logica.py` frente a `app.py`). Motivo: por confirmar.
- **Servidor de producción: gunicorn**, con entry point `app:app`.
- **`FLASK_DEBUG` se activa solo con la variable de entorno** (`app.py`), no está fijo en el código.

## 2026-12-14: repartir huecos, huecos libres hecho. descansos?
- Descansos 10 min modo básico, cambia con los perfiles
- perfil medusa: 1h- 15 min, perfil delfin: 40-10 min, perfil que no puede concentrarse mucho: 25-5
- horas max por dia

## 2026-12-23 pesos, organización
2 niveles de asignatura: 1= Normal, 2= Prioritario:
- mínimo de una sesión por asignatura no prioritaria
- división depende de las asignaturas y huecos presentes, metodo de mayor resto (Hamilton): cada asignatura se le asigna un peso, peso se multiplica por numero de sesiones, cada sesion se queda con el numero entero (ej: 3,2 = 3)
  *ej*: 14 huecos, dos asignaturas, mates prioritarias: 9/14 = 0.64 = 64% peso)
- intercaladas uniformemente, nunca dos veces seguida
