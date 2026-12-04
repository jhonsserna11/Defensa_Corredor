import pytest
from src.structures.Grafo import Grafo
from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_elevado import Arco_elevado

from src.services.construirGrafos import construirGrafos


# --------------------------------------------------
# CONSTRUCCIÓN DE GRAFOS
# --------------------------------------------------

def test_crear_grafo():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(2, 20, 20, TipoVertice.TRANSITO)
    v3 = Vertice(3, 30, 30, TipoVertice.TRANSITO)

    a1 = Arco_elevado(v1, v2, 10, 5)
    a2 = Arco_elevado(v2, v3, 15, 7)

    grafo = Grafo(
        [v1, v2, v3],
        [a1, a2],
        Arco_elevado
    )

    assert len(grafo.vertices) == 3
    assert len(grafo.arcos) == 2


# --------------------------------------------------
# LISTA DE ADYACENCIA
# --------------------------------------------------

def test_adyacencia_bidireccional():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(2, 20, 20, TipoVertice.TRANSITO)

    a1 = Arco_elevado(v1, v2, 10, 5)

    grafo = Grafo([v1, v2], [a1], Arco_elevado)

    assert grafo.adyacencias[1][2] is a1
    assert grafo.adyacencias[2][1] is a1


def test_adyacencia_conserva_identidad_del_arco():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(2, 20, 20, TipoVertice.TRANSITO)

    a1 = Arco_elevado(v1, v2, 10, 5)

    grafo = Grafo([v1, v2], [a1], Arco_elevado)

    assert grafo.adyacencias[1][2] is grafo.adyacencias[2][1]


def test_vertice_aislado():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(2, 20, 20, TipoVertice.TRANSITO)
    v3 = Vertice(3, 30, 30, TipoVertice.TRANSITO)

    a1 = Arco_elevado(v1, v2, 10, 5)

    grafo = Grafo([v1, v2, v3], [a1], Arco_elevado)

    assert grafo.adyacencias[3] == {}


# --------------------------------------------------
# VALIDACIONES DEL CONSTRUCTOR
# --------------------------------------------------

def test_rechazar_arcos_de_tipo_incorrecto():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    a1 = object()

    with pytest.raises(ValueError):
        Grafo([v1], [a1], Arco_elevado)


def test_rechazar_ids_duplicados():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(1, 20, 20, TipoVertice.TRANSITO)

    with pytest.raises(ValueError):
        Grafo([v1, v2], [], Arco_elevado)


def test_rechazar_extremos_inexistentes():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(2, 20, 20, TipoVertice.TRANSITO)
    v3 = Vertice(3, 30, 30, TipoVertice.TRANSITO)

    a1 = Arco_elevado(v1, v3, 10, 5)

    with pytest.raises(ValueError):
        Grafo([v1, v2], [a1], Arco_elevado)

def test_rechazar_arcos_paralelos():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(2, 20, 20, TipoVertice.TRANSITO)

    a1 = Arco_elevado(v1, v2, 10, 5)
    a2 = Arco_elevado(v1, v2, 15, 7)

    with pytest.raises(ValueError):
        Grafo([v1, v2], [a1, a2], Arco_elevado)


def test_rechazar_bucles():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)

    with pytest.raises(ValueError):
        a1 = Arco_elevado(v1, v1, 10, 5)


def test_rechazar_vertices_con_ids_duplicados():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(1, 20, 20, TipoVertice.TRANSITO)

    with pytest.raises(ValueError):
        Grafo([v1, v2], [], Arco_elevado)

def test_rechazar_arcos_duplicados():
    v1 = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    v2 = Vertice(2, 20, 20, TipoVertice.TRANSITO)

    a1 = Arco_elevado(v1, v2, 10, 5)
    a2 = Arco_elevado(v2, v1, 10, 5)

    with pytest.raises(ValueError):
        Grafo([v1, v2], [a1, a2], Arco_elevado)

def test_errorConMasDeUnaBase():
    v1 = Vertice(1, 1, 1, TipoVertice.BASE)
    v2 = Vertice(2, 2, 2, TipoVertice.BASE)
    arco = Arco_elevado(v1, v2, 5, 10)

    with pytest.raises(ValueError):
        construirGrafos([v1, v2], [arco], [], [])