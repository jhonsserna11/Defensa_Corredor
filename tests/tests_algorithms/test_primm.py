
from src.structures.Vertice import Vertice
from src.structures.Grafo import Grafo
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Puente import Puente
from src.algorithms.Primm import primm

import pytest


def crear_grafo(ids, conexiones):
    vertices = {
        id: Vertice(id, id * 10, 10, "transito")
        for id in ids
    }

    arcos = []

    for idA, idB, peso in conexiones:
        arco = Arco_elevado(
            vertices[idA],
            vertices[idB],
            peso,
            None
        )
        arcos.append(arco)

    return Grafo(list(vertices.values()), arcos, Arco_elevado)


def obtener_extremos(arbol):
    return {
        tuple(sorted((arco.vertices[0].id, arco.vertices[1].id)))
        for arco in arbol
    }


def test_prim_grafo_con_ciclos():
    conexiones = [
        (1, 2, 2),
        (1, 3, 4),
        (2, 3, 1),
        (2, 4, 5),
        (3, 4, 3),
        (4, 5, 2)
    ]

    grafo = crear_grafo([1, 2, 3, 4, 5], conexiones)

    arbol = primm(grafo, 1)

    assert obtener_extremos(arbol) == {
        (1, 2), (2, 3), (3, 4), (4, 5)
    }

    assert len(arbol) == 4


def test_prim_grafo_desconectado():
    conexiones = [
        (1, 2, 3),
        (2, 3, 2),
        (4, 5, 1),
        (5, 6, 4)
    ]

    grafo = crear_grafo([1, 2, 3, 4, 5, 6], conexiones)

    arbol = primm(grafo, 1)

    assert obtener_extremos(arbol) == {
        (1, 2), (2, 3)
    }


def test_prim_desempate():
    conexiones = [
        (1, 3, 1),
        (1, 2, 1),
        (2, 4, 2),
        (3, 4, 2)
    ]

    grafo = crear_grafo([1, 2, 3, 4], conexiones)

    arbol = primm(grafo, 1)

    assert obtener_extremos(arbol) == {
        (1, 2), (1, 3), (2, 4)
    }


def test_prim_vertice_aislado():
    grafo = crear_grafo([1, 2, 3], [])

    arbol = primm(grafo, 1)

    assert arbol == []


def test_prim_vertice_inexistente():
    grafo = crear_grafo([1, 2], [(1, 2, 5)])

    with pytest.raises(ValueError):
        primm(grafo, 99)
