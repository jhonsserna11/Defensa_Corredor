from src.structures.Grafo import Grafo
from src.structures.Vertice import Vertice

from src.domain.EstadoBatalla import EstadoBatalla

from src.services.calcularPesoCorredor import calcularPesoCorredor

"""
Implements Dijkstra's algorithm to find the minimum-cost path between two
vertices in a graph, using dynamically calculated corridor weights based
on the current battle state.
"""

def dijkstra(estadoActual: EstadoBatalla, grafo: Grafo, actual: Vertice, final: Vertice, excluidos=None):
    if not isinstance(estadoActual, EstadoBatalla) or not isinstance(grafo, Grafo) or not isinstance(actual, Vertice) or not isinstance(final, Vertice):
        raise ValueError("Dijkstra : parametros de tipo incorrectos")
    if not grafo.existeVertice(actual.id) or not grafo.existeVertice(final.id):
        raise ValueError("Los vertices 'actual' y 'final' deben pertenecer al Grafo")

    if excluidos is None:
        excluidos = set()
    elif actual.id in excluidos or final.id in excluidos:
        return [], -1

    if actual == final:
        return [], 0
    
    predecesores = {v.id: (v.id, None) for v in grafo.obtenerVertices()}
    predecesores[actual.id] = (actual.id, 0)

    fijados = []
    fijados.append(actual)

    while len(fijados) < len(grafo.obtenerVertices()):
        fijo_actual = fijados[-1]

        if fijo_actual == final:
            break

        for vecino in grafo.obtenerVecinos(fijo_actual.id):
            if vecino in fijados or vecino.id in excluidos:
                continue
            arco = grafo.obtenerArco(fijo_actual.id, vecino.id)
            peso = calcularPesoCorredor(estadoActual, arco)

            relax = predecesores[fijo_actual.id][1] + peso

            if predecesores[vecino.id][1] is None or relax < predecesores[vecino.id][1]:
                predecesores[vecino.id] = (fijo_actual.id, relax)

        minimo = (None, None)
        clave_minimo = None
        for v in predecesores:
            v_predecesor = grafo.obtenerVertice(v)
            if v_predecesor not in fijados and predecesores[v][1] is not None: 
                if minimo[1] is None or predecesores[v][1]<minimo[1]:
                    minimo = predecesores[v]
                    clave_minimo = v

        if minimo[0] is None or minimo[1] is None or clave_minimo is None:
            return [], -1

        fijados.append(grafo.obtenerVertice(clave_minimo))

    pila = []
    paso = final
    if predecesores[final.id][1] is None:
        return [], -1
    costo = predecesores[final.id][1]
    
    while paso != actual:
        pila.append(paso)
        paso = grafo.obtenerVertice(predecesores[paso.id][0])
    ruta = []
    while pila:
        ruta.append(pila.pop())

    return ruta, costo

    
    
