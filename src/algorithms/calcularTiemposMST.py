from src.structures.Arco_elevado import Arco_elevado
from collections import deque

"""Calculates walking travel times from the base to every vertex in a minimum spanning tree."""
def calcularTiemposMST(arbol: list[Arco_elevado], base: int):
    adyacenciasArbol = {base: {}}
    for arco in arbol:
        ext0 = arco.vertices[0].id
        ext1 = arco.vertices[1].id

        if ext0 not in adyacenciasArbol:
            adyacenciasArbol[ext0] = {}
        if ext1 not in adyacenciasArbol:
            adyacenciasArbol[ext1] = {}

        adyacenciasArbol[ext0][ext1] = arco
        adyacenciasArbol[ext1][ext0] = arco

    cola = deque()
    cola.append(base)

    tiempos = {
        vertice: -1 for vertice in adyacenciasArbol.keys()
    }
    tiempos[base] = 0

    while len(cola) > 0:
        actual = cola.popleft()

        vecinos = adyacenciasArbol[actual].keys()

        for vecino in vecinos:
            if tiempos[vecino] == -1:
                tiempos[vecino] = tiempos[actual] + adyacenciasArbol[actual][vecino].tPie
                cola.append(vecino)
    return tiempos
    