import pytest
from src.structures.Grafo import Grafo
from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_elevado import Arco_elevado
from src.algorithms.recorridosGrafo import BFS, DFS

def crearGrafo():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(2, 20, 20, TipoVertice.TRANSITO)
    v3 = Vertice(3, 30, 30, TipoVertice.TRANSITO)
    v4 = Vertice(4, 30, 30, TipoVertice.TRANSITO)
    v5 = Vertice(5, 30, 30, TipoVertice.TRANSITO)
    v6 = Vertice(6, 30, 30, TipoVertice.TRANSITO)
    v7 = Vertice(7, 30, 30, TipoVertice.TRANSITO)
    
    a1 = Arco_elevado(v1, v2, 10, 5)
    a2 = Arco_elevado(v1, v3, 15, 7)
    a3 = Arco_elevado(v2, v3, 15, 7)
    a4 = Arco_elevado(v2, v4, 15, 7)
    a5 = Arco_elevado(v2, v5, 15, 7)
    a6 = Arco_elevado(v3, v6, 15, 7)
    a7 = Arco_elevado(v3, v7, 15, 7)
    
    grafo = Grafo(
        [v1, v2, v3, v4, v5, v6, v7],
        [a1, a2, a3, a4, a5, a6, a7],
        Arco_elevado
    )
    return grafo

def test_recorrido():
    grafo = crearGrafo()
    assert BFS(grafo, 1) == [1, 2, 3, 4, 5, 6, 7]
    assert DFS(grafo, 1) == [1, 3, 7, 6, 2, 5, 4]

