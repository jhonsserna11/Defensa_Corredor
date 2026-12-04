
from src.structures.Grafo import Grafo
from src.structures.Vertice import Vertice

from src.domain.medioTransporte import MedioTransporte
from src.structures.Puente import Puente

"""Finds the shortest valid route for soldiers using Dijkstra's algorithm and transportation-specific edge weights."""
def dijkstraSoldados(grafo: Grafo, actual: Vertice, final: Vertice, medio: MedioTransporte):

    if (
        not isinstance(grafo, Grafo)
        or not isinstance(actual, Vertice)
        or not isinstance(final, Vertice)
        or not isinstance(medio, MedioTransporte)
    ):
        raise ValueError("Dijkstra soldados: parámetros de tipo incorrecto")

    if not grafo.existeVertice(actual.id) or not grafo.existeVertice(final.id):
        raise ValueError("Los vértices deben pertenecer al grafo")

    if actual.id == final.id:
        return [], 0

    distancias = {v.id: None for v in grafo.obtenerVertices()}
    predecesores = {}

    distancias[actual.id] = 0
    fijados = set()

    while True:
        candidato = None

        for id_vertice, distancia in distancias.items():
            if id_vertice in fijados or distancia is None:
                continue

            if candidato is None or distancia < distancias[candidato]:
                candidato = id_vertice

        # No reachable vertices remain
        if candidato is None:
            break

        if candidato == final.id:
            break

        fijados.add(candidato)

        for vecino in grafo.obtenerVecinos(candidato):

            if vecino.id in fijados:
                continue

            arco = grafo.obtenerArco(candidato, vecino.id)

            # A destroyed bridge allows for no further crossings.
            if isinstance(arco, Puente) and not arco.habilitado:
                continue

            if medio == MedioTransporte.PIE:
                peso = arco.tPie
            else:
                peso = arco.tMoto

            # This mode of transport is not permitted in the archway.
            if peso is None:
                continue

            nueva_distancia = distancias[candidato] + peso

            if (
                distancias[vecino.id] is None
                or nueva_distancia < distancias[vecino.id]
            ):
                distancias[vecino.id] = nueva_distancia
                predecesores[vecino.id] = candidato

    if distancias[final.id] is None:
        return [], -1

    # Reconstruct the route from the destination to the origin
    pila = []
    paso = final.id

    while paso != actual.id:
        pila.append(grafo.obtenerVertice(paso))
        paso = predecesores[paso]

    ruta = list(reversed(pila))

    return ruta, distancias[final.id]
