from src.structures.Grafo import Grafo
from collections import deque

"""Provides iterative breadth-first and depth-first graph traversal algorithms."""
def BFS(grafo: Grafo, idinicial: int):
    if not grafo.existeVertice(idinicial):
        raise ValueError("El id inicial de BFS no existe.")
    
    cola = deque()
    marcas = []
    cola.append(idinicial)
    while len(cola) > 0:
        actual = cola.popleft()
        marcas.append(actual)

        vecinos = grafo.obtenerVecinos(actual)
        for vecino in vecinos: 
            if not vecino.id in marcas and not vecino.id in cola:
                cola.append(vecino.id)
    return marcas

def DFS(grafo: Grafo, idinicial: int):
    if not grafo.existeVertice(idinicial):
        raise ValueError(f"el id inicial no existe en el grafo")

    pila = []
    marcas = []
    pila.append(idinicial)
    while len(pila) > 0:
        actual = pila.pop()
        marcas.append(actual)

        vecinos = grafo.obtenerVecinos(actual)
        for vecino in vecinos:
            if not vecino.id in marcas and not vecino.id in pila:
                pila.append(vecino.id)
    return marcas