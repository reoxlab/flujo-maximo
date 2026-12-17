# Flujo máximo en Morelia: el cuello de botella del centro — Reox Lab

Vídeo corto de la serie **Algoritmos en Morelia**: Flujo máximo (Dinic) del centro a la salida norte sobre las calles reales, con capacidad supuesta por tramo; el corte mínimo muestra el cuello de botella.

## Cifras medidas

- Flujo máximo: **81 coches/min** (capacidades supuestas 8–40 según tramo)
- Corte mínimo: **10 calles saturadas**, capacidad 81 coches/min
- Caminos de aumento: **17**

## Cómo correr

```sh
python3 modelo.py       # mide e imprime las cifras (cifras.json)
python3 test_modelo.py  # tests del modelo
python3 render.py       # vídeo 1080×1920, 45 s (necesita ffmpeg y PIL)
```

El grafo vial (`datos/morelia.json.gz`, 64 115 nodos y 77 782 tramos) se
descargó de OpenStreetMap con `descargar_grafo.py` (Overpass API) y se
reutiliza en toda la serie. La música es el tema propio de Reox Lab
(CC0 1.0), variante «ambiente» derivada del slug.

## Datos y licencias

Calles © colaboradores de OpenStreetMap, licencia ODbL.
Código y vídeo: Reox Lab. Simulado con Python.
