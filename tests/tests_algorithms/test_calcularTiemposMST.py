import pytest

from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_elevado import Arco_elevado
from src.algorithms.calcularTiemposMST import calcularTiemposMST


def crear_arbol_lineal():
    v1 = Vertice(1, 10, 10, TipoVertice.BASE)
    v2 = Vertice(2, 20, 10, TipoVertice.TRANSITO)
    v3 = Vertice(3, 30, 10, TipoVertice.TRANSITO)
    v4 = Vertice(4, 40, 10, TipoVertice.TRANSITO)

    return [
        Arco_elevado(v1, v2, 5, 3),
        Arco_elevado(v2, v3, 3, 2),
        Arco_elevado(v3, v4, 7, 4)
    ]


def test_calcular_tiempos_arbol_lineal():
    arbol = crear_arbol_lineal()

    resultado = calcularTiemposMST(arbol, 1)

    assert resultado == {
        1: 0,
        2: 5,
        3: 8,
        4: 15
    }


def test_calcular_tiempos_arbol_ramificado():
    v1 = Vertice(1, 10, 10, TipoVertice.BASE)
    v2 = Vertice(2, 20, 10, TipoVertice.TRANSITO)
    v3 = Vertice(3, 10, 20, TipoVertice.TRANSITO)
    v4 = Vertice(4, 30, 10, TipoVertice.TRANSITO)
    v5 = Vertice(5, 10, 30, TipoVertice.CANDIDATO_TORRE, 10.5)

    arbol = [
        Arco_elevado(v1, v2, 5, 3),
        Arco_elevado(v1, v3, 4, 2),
        Arco_elevado(v2, v4, 6, 4),
        Arco_elevado(v3, v5, 8, 5)
    ]

    resultado = calcularTiemposMST(arbol, 1)

    assert resultado == {
        1: 0,
        2: 5,
        3: 4,
        4: 11,
        5: 12
    }

def test_calcular_tiempos_base_aislada():
    resultado = calcularTiemposMST([], 1)

    assert resultado == {1: 0}

def test_calcular_tiempos_arbol_arcos_desordenados():
    v1 = Vertice(1, 10, 10, TipoVertice.BASE)
    v2 = Vertice(2, 20, 10, TipoVertice.TRANSITO)
    v3 = Vertice(3, 30, 10, TipoVertice.TRANSITO)
    v4 = Vertice(4, 40, 10, TipoVertice.TRANSITO)

    arbol = [
        Arco_elevado(v4, v3, 7, 4),
        Arco_elevado(v2, v1, 5, 3),
        Arco_elevado(v3, v1, 4, 2)
    ]

    resultado = calcularTiemposMST(arbol, 3)

    assert resultado == {
        3: 0,
        4: 7,
        1: 4,
        2: 9
    }