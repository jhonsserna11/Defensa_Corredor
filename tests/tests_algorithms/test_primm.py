
from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Grafo import Grafo
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Puente import Puente
from src.algorithms.Primm import primm

import pytest


def crear_grafo(ids, conexiones):
    vertices = {
        id: Vertice(id, id * 10, 10, TipoVertice.TRANSITO)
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

def crear_grafo_conPuente(ids, conexiones):
    vertices = {
        id: Vertice(id, id * 10, 10, TipoVertice.TRANSITO)
        for id in ids
    }

    arcos = []

    for idA, idB, peso in conexiones:
        arco = Puente(
            vertices[idA],
            vertices[idB],
            peso,
            5,
            3,
            1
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

def test_prim_arcoConPesoNone():
    grafo = crear_grafo([1, 2, 3], [(1, 2, 1), (2, 3, None)])
    arbol = primm(grafo, 2)

    assert obtener_extremos(arbol)=={
        (1, 2)
    }

def test_prim_puenteDeshabilitado():
    grafo = crear_grafo_conPuente([1, 2, 3, 4, 5], [(1, 2, 2), (1, 3, 2), (2, 4, None), (4, 5, 2)])
    puente = grafo.obtenerArco(4, 5)
    puente.habilitado = False

    arbol = primm(grafo, 1)
    assert obtener_extremos(arbol) == {
        (1, 2), (1, 3)
    }

def test_prim_devuelveObjetosOriginales():
    grafo = crear_grafo([1, 2, 3], [(1, 2, 1), (2, 3, 2), (1, 3, 5)])
    original = grafo.obtenerArco(2, 3)
    arbol = primm(grafo, 1)

    assert obtener_extremos(arbol) == {
        (1, 2), (2, 3)
    }
    assert any(arco is original for arco in arbol)