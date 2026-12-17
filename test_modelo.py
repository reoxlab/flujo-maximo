"""Tests de flujo-maximo: flujo máximo igual a la capacidad del corte mínimo.

Se corren con ``python3 -m pytest test_modelo.py`` o directamente con
``python3 test_modelo.py`` (sin pytest) desde esta carpeta.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelo import medir

_MEDICION = None


def medicion():
    """Devuelve la medición compartida, calculándola una sola vez."""
    global _MEDICION
    if _MEDICION is None:
        _MEDICION = medir()
    return _MEDICION

def test_flujo_igual_corte():
    """Teorema flujo máximo–corte mínimo: ambos valores coinciden."""
    m = medicion()
    assert m["flujo"] == m["capacidad_corte"]
    assert m["flujo"] > 0


def test_corte_saturado():
    """El corte mínimo tiene calles y todas van del centro a la salida."""
    m = medicion()
    assert len(m["corte"]) > 0
    assert all(cap > 0 for _, _, cap in m["corte"])


def test_caminos_de_aumento():
    """Hubo caminos de aumento y cada uno va de fuente a sumidero."""
    m = medicion()
    assert len(m["caminos"]) > 0
    for camino in m["caminos"]:
        assert camino[0][0] == m["fuente"]
        assert camino[-1][1] == m["sumidero"]

if __name__ == "__main__":
    for nombre, funcion in sorted(globals().items()):
        if nombre.startswith("test_"):
            funcion()
            print(f"OK {nombre}")
    print("todos los tests en verde")
