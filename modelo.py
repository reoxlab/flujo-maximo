#!/usr/bin/env python3
"""Flujo máximo en las calles reales de Morelia (Reox Lab).

¿Cuántos coches por minuto pueden ir del centro (radio de 400 m de la
Catedral) a la salida norte (radio de 400 m del Estadio Morelos) si
cada calle tiene una capacidad? Las calles son las
reales de OpenStreetMap; la capacidad es un supuesto declarado: crece
con la longitud del tramo (los tramos largos se tratan como avenidas),
entre 8 y 40 coches/min. El flujo máximo se calcula con Dinic
(Ford-Fulkerson por capas) y el corte mínimo muestra el cuello de
botella: las calles saturadas que separan el centro de la salida.

Al ejecutarse imprime las cifras medidas y las guarda en cifras.json.
"""

import json
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafo import cargar_grafo, haversine_m, nodo_mas_cercano

CATEDRAL = (19.7026, -101.1949)
ESTADIO_MORELOS = (19.7328, -101.1819)
CAP_MIN, CAP_MAX = 8, 40  # coches/min, supuesto declarado


def capacidad(longitud_m):
    """Capacidad supuesta de una calle según su longitud, en coches/min.

    Parámetros: longitud del tramo en metros.
    Devuelve: entero entre CAP_MIN y CAP_MAX; tramos largos (avenidas)
    admiten más coches. Es un supuesto del modelo, no un dato medido.
    """
    return max(CAP_MIN, min(CAP_MAX, round(longitud_m / 12.0)))


class Dinic:
    """Flujo máximo de Dinic sobre la red vial con capacidades supuestas.

    Guarda aristas directas e inversas (residuales) para poder deshacer
    flujo cuando un camino de aumento se equivoca, como manda
    Ford-Fulkerson; Dinic agrupa los aumentos por capas de distancia.
    """

    def __init__(self, nodos):
        """Prepara la red residual vacía para los nodos dados.

        Parámetros: iterable de ids de nodo. No devuelve nada.
        """
        self.ady = {v: [] for v in nodos}

    def agregar(self, a, b, cap):
        """Agrega una calle dirigida a→b con capacidad y su residual.

        Parámetros: extremos y capacidad en coches/min. No devuelve nada.
        Cada arista es [destino, capacidad_restante, índice_inversa, cap].
        """
        self.ady[a].append([b, cap, len(self.ady[b]), cap])
        self.ady[b].append([a, 0, len(self.ady[a]) - 1, 0])

    def _capas(self, fuente, sumidero):
        """Niveles BFS de la red residual desde la fuente.

        Parámetros: fuente y sumidero.
        Devuelve: dict de nivel por nodo alcanzable (vacío de sumidero si
        ya no hay camino de aumento).
        """
        nivel = {fuente: 0}
        cola = deque([fuente])
        while cola:
            v = cola.popleft()
            for destino, resto, _, _ in self.ady[v]:
                if resto > 0 and destino not in nivel:
                    nivel[destino] = nivel[v] + 1
                    cola.append(destino)
        return nivel

    def _empujar(self, v, sumidero, flujo, nivel, puntero, camino):
        """Empuja flujo por un camino de aumento dentro de las capas.

        Parámetros: nodo actual, sumidero, flujo disponible, niveles,
        punteros de arista por nodo y camino recorrido (para registrar).
        Devuelve: flujo efectivamente empujado hasta el sumidero.
        """
        if v == sumidero:
            return flujo
        while puntero[v] < len(self.ady[v]):
            arista = self.ady[v][puntero[v]]
            destino, resto, inversa, _ = arista
            if resto > 0 and nivel.get(destino, -1) == nivel[v] + 1:
                empujado = self._empujar(destino, sumidero,
                                         min(flujo, resto), nivel,
                                         puntero, camino)
                if empujado:
                    arista[1] -= empujado
                    self.ady[destino][inversa][1] += empujado
                    camino.append((v, destino))
                    return empujado
            puntero[v] += 1
        return 0

    def flujo_maximo(self, fuente, sumidero):
        """Calcula el flujo máximo fuente→sumidero por fases de Dinic.

        Parámetros: fuente y sumidero.
        Devuelve: (flujo_total, caminos) con los caminos de aumento
        usados (cada uno lista de pares de nodos) en orden.
        """
        sys.setrecursionlimit(100000)
        total, caminos = 0, []
        while True:
            nivel = self._capas(fuente, sumidero)
            if sumidero not in nivel:
                return total, caminos
            puntero = {v: 0 for v in self.ady}
            while True:
                camino = []
                empujado = self._empujar(fuente, sumidero, 10 ** 9,
                                         nivel, puntero, camino)
                if not empujado:
                    break
                total += empujado
                caminos.append(camino[::-1])


def medir():
    """Corre Dinic de la Catedral al Estadio Morelos y mide el corte.

    Devuelve: dict con nodos, vista, panel de animación, flujo máximo,
    caminos de aumento y calles saturadas del corte mínimo.
    """
    nodos, aristas = cargar_grafo()
    fuente = nodo_mas_cercano(nodos, *CATEDRAL)[0]
    sumidero = nodo_mas_cercano(nodos, *ESTADIO_MORELOS)[0]

    red = Dinic(list(nodos) + ["CENTRO", "SALIDA"])
    # Superfuente y supersumidero: todo el centro alimenta la red y
    # toda la zona de salida la recibe (capacidad infinita práctica).
    for nodo, (lat, lon) in nodos.items():
        if haversine_m(lat, lon, *CATEDRAL) <= 400.0:
            red.agregar("CENTRO", nodo, 10 ** 6)
        if haversine_m(lat, lon, *ESTADIO_MORELOS) <= 400.0:
            red.agregar(nodo, "SALIDA", 10 ** 6)
    calles = []
    for a, b, longitud, unico in aristas:
        cap = capacidad(longitud)
        red.agregar(a, b, cap)
        calles.append((a, b, cap))
        if not unico:
            red.agregar(b, a, cap)
            calles.append((b, a, cap))
    flujo, caminos = red.flujo_maximo("CENTRO", "SALIDA")

    # Corte mínimo: nodos alcanzables desde la fuente en la residual.
    alcanzables = set(red._capas("CENTRO", "SALIDA"))
    corte = []
    for a, b, cap in calles:
        if a in alcanzables and b not in alcanzables:
            # Saturada si su residual directa quedó en cero.
            resto = min(e[1] for e in red.ady[a] if e[0] == b and e[3] == cap)
            if resto == 0:
                corte.append((a, b, cap))
    capacidad_corte = sum(cap for _, _, cap in corte)

    segmentos = []
    for camino in caminos:
        for a, b in camino:
            if isinstance(a, int) and isinstance(b, int):
                segmentos.append((a, b, "dorado", 4))
    for a, b, _ in corte:
        segmentos.append((a, b, "vino", 7))
    marcas = [(fuente, "Catedral", "blanco", 13),
              (sumidero, "Estadio Morelos", "vino", 13)]
    marcas += [(a, "", "vino", 11) for a, _, _ in corte]
    paneles = [{
        "nombre": "Caminos de aumento · corte en vino",
        "segmentos": segmentos, "marcas": marcas, "rutas": [],
        "contador": {"plantilla": "{v} coches/min de flujo",
                     "inicio": 0, "fin": flujo},
    }]
    ids_vista = {fuente, sumidero}
    for camino in caminos:
        for a, b in camino:
            if isinstance(a, int):
                ids_vista.add(a)
            if isinstance(b, int):
                ids_vista.add(b)
    return {
        "nodos": nodos, "aristas_vista": aristas,
        "recuadro_ids": list(ids_vista), "paneles": paneles,
        "fuente": "CENTRO", "sumidero": "SALIDA",
        "flujo": flujo, "caminos": caminos,
        "corte": corte, "capacidad_corte": capacidad_corte,
    }


def cifras(medicion):
    """Extrae las cifras publicables de una medición.

    Parámetros: el dict de ``medir``.
    Devuelve: dict JSON-serializable con flujo máximo, calles saturadas
    del corte, su capacidad y caminos de aumento usados.
    """
    return {
        "flujo_coches_min": medicion["flujo"],
        "calles_saturadas_corte": len(medicion["corte"]),
        "capacidad_corte": medicion["capacidad_corte"],
        "caminos_aumento": len(medicion["caminos"]),
        "capacidad_supuesta": f"{CAP_MIN}–{CAP_MAX} coches/min según tramo",
    }


def main():
    """Mide, guarda cifras.json junto a este archivo e imprime el resumen."""
    datos = cifras(medir())
    ruta = Path(__file__).resolve().parent / "cifras.json"
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False))
    print(f"flujo máximo: {datos['flujo_coches_min']} coches/min")
    print(f"corte mínimo: {datos['calles_saturadas_corte']} calles "
          f"saturadas, capacidad {datos['capacidad_corte']}")
    print(f"caminos de aumento: {datos['caminos_aumento']}")


if __name__ == "__main__":
    main()
