
"""Tests for the ground transport order service."""

import pytest

from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Grafo import Grafo

from src.domain.Torre import Torre
from src.domain.EstadoBatalla import EstadoBatalla
from src.domain.Presupuesto import Presupuesto
from src.domain.Soldado import Soldado, EspecialidadSoldado

from src.domain.medioTransporte import MedioTransporte
from src.services.transporteSoldados import ordenarTransporteSoldados


# Test helper

def crear_estado_prueba():
    base = Vertice(1, 10, 10, TipoVertice.BASE)

    candidata = Vertice(
        2, 30, 10, TipoVertice.CANDIDATO_TORRE,
        radioVigilancia=10
    )

    arco = Arco_elevado(base, candidata, 5, 3)
    grafo = Grafo([base, candidata], [arco], Arco_elevado)

    torre = Torre(candidata, 2)

    soldados = {
        1: Soldado(1, EspecialidadSoldado.INFANTERIA, base),
        2: Soldado(2, EspecialidadSoldado.FRANCOTIRADOR, base)
    }

    torres = {2: torre}

    estado = EstadoBatalla(
        torres=torres,
        soldados=soldados,
        convoy=None,
        helicopteros={},
        presupuesto=Presupuesto(1000),
        alpha=0.5,
        beta=0.1
    )

    return grafo, estado, torre


# Tests

def test_transporte_un_soldado_a_pie():
    grafo, estado, torre = crear_estado_prueba()

    operacion = ordenarTransporteSoldados(
        estado, grafo, [1], 2, MedioTransporte.PIE
    )

    assert operacion.id == 1
    assert operacion.soldados[0].id == 1
    assert operacion.soldados[0].estado.value == "transito"
    assert torre.reservas == 1
    assert estado.operacionesTransporte[1] is operacion


def test_transporte_dos_soldados_en_motocicleta():
    grafo, estado, torre = crear_estado_prueba()

    operacion = ordenarTransporteSoldados(
        estado, grafo, [1, 2], 2, MedioTransporte.MOTOCICLETA
    )

    assert len(operacion.soldados) == 2
    assert all(s.estado.value == "transito" for s in operacion.soldados)
    assert all(s.torre_asignada is torre for s in operacion.soldados)
    assert torre.reservas == 2
    assert len(estado.operacionesTransporte) == 1


def test_rechaza_dos_soldados_a_pie_sin_modificar_estado():
    grafo, estado, torre = crear_estado_prueba()

    with pytest.raises(ValueError):
        ordenarTransporteSoldados(
            estado, grafo, [1, 2], 2, MedioTransporte.PIE
        )

    assert all(s.estado.value == "base" for s in estado.soldados.values())
    assert torre.reservas == 0
    assert estado.operacionesTransporte == {}


def test_rechaza_soldado_inexistente():
    grafo, estado, torre = crear_estado_prueba()

    with pytest.raises(ValueError):
        ordenarTransporteSoldados(
            estado, grafo, [99], 2, MedioTransporte.PIE
        )

    assert torre.reservas == 0
    assert estado.operacionesTransporte == {}


def test_rechaza_soldado_ya_en_transito():
    grafo, estado, torre = crear_estado_prueba()

    estado.soldados[1].iniciar_transito(torre)

    with pytest.raises(ValueError):
        ordenarTransporteSoldados(
            estado, grafo, [1], 2, MedioTransporte.PIE
        )

    assert torre.reservas == 0
    assert estado.operacionesTransporte == {}
