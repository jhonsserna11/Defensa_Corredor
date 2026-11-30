
from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Grafo import Grafo
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Puente import Puente

from src.domain.medioTransporte import MedioTransporte
from src.algorithms.dijkstraSoldados import dijkstraSoldados

import pytest


def crear_vertices(ids):
    return {
        id: Vertice(
            id,
            id * 10,
            10,
            TipoVertice.BASE if id == 1 else TipoVertice.TRANSITO
        )
        for id in ids
    }


def crear_grafo(ids, conexiones):
    vertices = crear_vertices(ids)
    arcos = []

    for idA, idB, tPie, tMoto in conexiones:
        arco = Arco_elevado(
            vertices[idA],
            vertices[idB],
            tPie,
            tMoto
        )
        arcos.append(arco)

    return Grafo(list(vertices.values()), arcos, Arco_elevado)


def crear_grafo_conPuentes(ids, conexiones):
    vertices = crear_vertices(ids)
    arcos = []

    for idA, idB, tPie, tMoto in conexiones:
        arco = Puente(
            vertices[idA],
            vertices[idB],
            tPie,
            tMoto,
            5,
            5
        )
        arcos.append(arco)

    return Grafo(list(vertices.values()), arcos, Arco_elevado)


def obtener_ids_ruta(ruta):
    return [vertice.id for vertice in ruta]


def test_dijkstraSoldados_rutaMasCortaAPie():
    conexiones = [
        (1, 2, 2, 8),
        (2, 4, 2, 8),
        (1, 3, 4, 1),
        (3, 4, 4, 1)
    ]

    grafo = crear_grafo([1, 2, 3, 4], conexiones)

    ruta, costo = dijkstraSoldados(
        grafo,
        grafo.obtenerVertice(1),
        grafo.obtenerVertice(4),
        MedioTransporte.PIE
    )

    assert obtener_ids_ruta(ruta) == [2, 4]
    assert costo == 4


def test_dijkstraSoldados_rutaMasCortaEnMoto():
    conexiones = [
        (1, 2, 2, 8),
        (2, 4, 2, 8),
        (1, 3, 4, 1),
        (3, 4, 4, 1)
    ]

    grafo = crear_grafo([1, 2, 3, 4], conexiones)

    ruta, costo = dijkstraSoldados(
        grafo,
        grafo.obtenerVertice(1),
        grafo.obtenerVertice(4),
        MedioTransporte.MOTOCICLETA
    )

    assert obtener_ids_ruta(ruta) == [3, 4]
    assert costo == 2


def test_dijkstraSoldados_puenteDeshabilitado():
    conexiones = [
        (1, 2, 2, 8),
        (2, 4, 2, 8),
        (1, 3, 4, 1),
        (3, 4, 4, 1)
    ]

    grafo = crear_grafo_conPuentes([1, 2, 3, 4], conexiones)

    puente = grafo.obtenerArco(1, 2)
    puente.resisActual = 0
    puente.habilitado = False

    ruta, costo = dijkstraSoldados(
        grafo,
        grafo.obtenerVertice(1),
        grafo.obtenerVertice(4),
        MedioTransporte.PIE
    )

    assert obtener_ids_ruta(ruta) == [3, 4]
    assert costo == 8


def test_dijkstraSoldados_arcoSinConexionAPie():
    conexiones = [
        (1, 2, None, 3)
    ]

    grafo = crear_grafo([1, 2], conexiones)

    ruta, costo = dijkstraSoldados(
        grafo,
        grafo.obtenerVertice(1),
        grafo.obtenerVertice(2),
        MedioTransporte.PIE
    )

    assert ruta == []
    assert costo == -1


def test_dijkstraSoldados_arcoSinConexionEnMoto():
    conexiones = [
        (1, 2, 3, None)
    ]

    grafo = crear_grafo([1, 2], conexiones)

    ruta, costo = dijkstraSoldados(
        grafo,
        grafo.obtenerVertice(1),
        grafo.obtenerVertice(2),
        MedioTransporte.MOTOCICLETA
    )

    assert ruta == []
    assert costo == -1


def test_dijkstraSoldados_destinoDesconectado():
    conexiones = [
        (1, 2, 2, 3)
    ]

    grafo = crear_grafo([1, 2, 3], conexiones)

    ruta, costo = dijkstraSoldados(
        grafo,
        grafo.obtenerVertice(1),
        grafo.obtenerVertice(3),
        MedioTransporte.PIE
    )

    assert ruta == []
    assert costo == -1


def test_dijkstraSoldados_mismoVertice():
    grafo = crear_grafo([1, 2], [(1, 2, 2, 3)])

    ruta, costo = dijkstraSoldados(
        grafo,
        grafo.obtenerVertice(1),
        grafo.obtenerVertice(1),
        MedioTransporte.PIE
    )

    assert ruta == []
    assert costo == 0


def test_dijkstraSoldados_verticeInexistente():
    grafo = crear_grafo([1, 2], [(1, 2, 2, 3)])

    with pytest.raises(ValueError):
        dijkstraSoldados(
            grafo,
            grafo.obtenerVertice(1),
            Vertice(99, 100, 100, TipoVertice.TRANSITO),
            MedioTransporte.PIE
        )


def test_dijkstraSoldados_parametroMedioIncorrecto():
    grafo = crear_grafo([1, 2], [(1, 2, 2, 3)])

    with pytest.raises(ValueError):
        dijkstraSoldados(
            grafo,
            grafo.obtenerVertice(1),
            grafo.obtenerVertice(2),
            "pie"
        )
