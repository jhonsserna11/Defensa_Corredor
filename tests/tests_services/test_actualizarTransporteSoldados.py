from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Grafo import Grafo
from src.structures.Puente import Puente

from src.domain.Torre import Torre
from src.domain.EstadoBatalla import EstadoBatalla
from src.domain.Presupuesto import Presupuesto
from src.domain.Soldado import Soldado, EspecialidadSoldado

from src.domain.medioTransporte import MedioTransporte

from src.services.transporteSoldados import ordenarTransporteSoldados
from src.services.actualizarTransporteSoldados import (
    actualizarTransporteSoldados
)

from src.domain.OperacionTransporte import EstadoOperacionTransporte

"""Tests for ground transport operation updates."""

def crear_estado_prueba():
    base = Vertice(1, 10, 10, TipoVertice.BASE)
    transito = Vertice(2, 30, 10, TipoVertice.TRANSITO)
    candidata = Vertice(
        3, 50, 10,
        TipoVertice.CANDIDATO_TORRE,
        radioVigilancia=10
    )

    arco1 = Arco_elevado(base, transito, 2, 1)
    arco2 = Arco_elevado(transito, candidata, 3, 2)

    grafo = Grafo(
        [base, transito, candidata],
        [arco1, arco2],
        Arco_elevado
    )

    torre = Torre(candidata, 2)

    soldados = {
        1: Soldado(
            1,
            EspecialidadSoldado.INFANTERIA,
            base
        )
    }

    estado = EstadoBatalla(
        torres={3: torre},
        soldados=soldados,
        convoy=None,
        helicopteros={},
        presupuesto=Presupuesto(1000),
        alpha=0.5,
        beta=0.1
    )

    return grafo, estado, torre, base, transito, candidata


def test_soldado_completa_un_tramo_y_avanza_parcialmente_en_el_siguiente():
    grafo, estado, torre, base, transito, candidata = crear_estado_prueba()

    operacion = ordenarTransporteSoldados(
        estado,
        grafo,
        [1],
        3,
        MedioTransporte.PIE
    )

    # First segment takes 2 seconds.
    # The second segment takes 3 seconds.
    actualizarTransporteSoldados(estado, grafo, 2.5)

    assert operacion.vertice_actual.id == transito.id
    assert operacion.arco_actual is not None
    assert operacion.tiempo_transcurrido_arco == 0.5

    assert estado.soldados[1].ubicacion_actual.id == transito.id
    assert operacion.estado is EstadoOperacionTransporte.ACTIVA

    # The remaining 2.5 seconds complete the second segment.
    actualizarTransporteSoldados(estado, grafo, 2.5)

    assert operacion.vertice_actual.id == candidata.id
    assert operacion.arco_actual is None

    assert operacion.estado is EstadoOperacionTransporte.COMPLETADA
    assert estado.soldados[1].estado.value == "torre"

    assert len(torre.soldados_actuales) == 1
    assert torre.reservas == 0


def test_motocicleta_desgasta_puente_al_completar_cruce():
    base = Vertice(1, 10, 10, TipoVertice.BASE)
    candidata = Vertice(
        2, 30, 10,
        TipoVertice.CANDIDATO_TORRE,
        radioVigilancia=10
    )

    puente = Puente(
        base, candidata,
        2, 1,
        resisMax=3,
        resisActual=2
    )

    grafo = Grafo(
        [base, candidata],
        [puente],
        Arco_elevado
    )

    torre = Torre(candidata, 2)

    soldados = {
        1: Soldado(1, EspecialidadSoldado.INFANTERIA, base)
    }

    estado = EstadoBatalla(
        torres={2: torre},
        soldados=soldados,
        convoy=None,
        helicopteros={},
        presupuesto=Presupuesto(1000),
        alpha=0.5,
        beta=0.1
    )

    operacion = ordenarTransporteSoldados(
        estado,
        grafo,
        [1],
        2,
        MedioTransporte.MOTOCICLETA
    )

    # The motorcycle starts crossing the bridge.
    actualizarTransporteSoldados(estado, grafo, 0.5)

    assert puente.resisActual == 2
    assert puente.habilitado is True

    # The crossing finishes.
    actualizarTransporteSoldados(estado, grafo, 0.5)

    assert puente.resisActual == 1
    assert puente.habilitado is True
    assert operacion.estado is EstadoOperacionTransporte.COMPLETADA


def test_motocicleta_destruye_puente_al_completar_cruce():
    base = Vertice(1, 10, 10, TipoVertice.BASE)
    candidata = Vertice(
        2, 30, 10,
        TipoVertice.CANDIDATO_TORRE,
        radioVigilancia=10
    )

    puente = Puente(
        base, candidata,
        2, 1,
        resisMax=1,
        resisActual=1
    )

    grafo = Grafo(
        [base, candidata],
        [puente],
        Arco_elevado
    )

    torre = Torre(candidata, 2)

    soldados = {
        1: Soldado(1, EspecialidadSoldado.INFANTERIA, base)
    }

    estado = EstadoBatalla(
        torres={2: torre},
        soldados=soldados,
        convoy=None,
        helicopteros={},
        presupuesto=Presupuesto(1000),
        alpha=0.5,
        beta=0.1
    )

    operacion = ordenarTransporteSoldados(
        estado,
        grafo,
        [1],
        2,
        MedioTransporte.MOTOCICLETA
    )

    actualizarTransporteSoldados(estado, grafo, 1)

    assert puente.resisActual == 0
    assert puente.habilitado is False
    assert operacion.estado is EstadoOperacionTransporte.COMPLETADA
    assert len(torre.soldados_actuales) == 1



def test_recalcula_ruta_cuando_otro_transporte_destruye_puente():
    base = Vertice(1, 10, 10, TipoVertice.BASE)
    transito = Vertice(2, 30, 10, TipoVertice.TRANSITO)
    candidata = Vertice(
        3, 50, 10,
        TipoVertice.CANDIDATO_TORRE,
        radioVigilancia=10
    )

    puente = Puente(
        base, candidata,
        1, 1,
        resisMax=1,
        resisActual=1
    )

    arco_alternativo_1 = Arco_elevado(
        base, transito, 2, 2
    )
    arco_alternativo_2 = Arco_elevado(
        transito, candidata, 2, 2
    )

    grafo = Grafo(
        [base, transito, candidata],
        [puente, arco_alternativo_1, arco_alternativo_2],
        Arco_elevado
    )

    torre = Torre(candidata, 2)

    soldados = {
        1: Soldado(1, EspecialidadSoldado.INFANTERIA, base),
        2: Soldado(2, EspecialidadSoldado.FRANCOTIRADOR, base)
    }

    estado = EstadoBatalla(
        torres={3: torre},
        soldados=soldados,
        convoy=None,
        helicopteros={},
        presupuesto=Presupuesto(1000),
        alpha=0.5,
        beta=0.1
    )

    # The motorcycle operation is registered first.
    operacion_moto = ordenarTransporteSoldados(
        estado,
        grafo,
        [1],
        3,
        MedioTransporte.MOTOCICLETA
    )

    # The walking operation initially plans to use the bridge.
    operacion_pie = ordenarTransporteSoldados(
        estado,
        grafo,
        [2],
        3,
        MedioTransporte.PIE
    )

    assert operacion_pie.ruta[0].id == candidata.id

    # The motorcycle crosses and destroys the bridge.
    # The walking operation must recalculate its route.
    actualizarTransporteSoldados(estado, grafo, 1)

    assert puente.habilitado is False

    # The walking operation must now use the alternative route.
    assert operacion_pie.ruta[0].id == transito.id

    assert operacion_pie.arco_actual is not None
    assert operacion_pie.vertice_actual.id == base.id
    assert operacion_pie.tiempo_transcurrido_arco == 1

    assert operacion_moto.estado is EstadoOperacionTransporte.COMPLETADA
    assert operacion_pie.estado is EstadoOperacionTransporte.ACTIVA


def test_operacion_espera_cuando_no_existe_ruta_alternativa():
    base = Vertice(1, 10, 10, TipoVertice.BASE)
    candidata = Vertice(
        2, 30, 10,
        TipoVertice.CANDIDATO_TORRE,
        radioVigilancia=10
    )

    puente = Puente(
        base, candidata,
        2, 1,
        resisMax=1,
        resisActual=1
    )

    grafo = Grafo(
        [base, candidata],
        [puente],
        Arco_elevado
    )

    torre = Torre(candidata, 2)

    soldados = {
        1: Soldado(1, EspecialidadSoldado.INFANTERIA, base),
        2: Soldado(2, EspecialidadSoldado.FRANCOTIRADOR, base)
    }

    estado = EstadoBatalla(
        torres={2: torre},
        soldados=soldados,
        convoy=None,
        helicopteros={},
        presupuesto=Presupuesto(1000),
        alpha=0.5,
        beta=0.1
    )

    operacion_moto = ordenarTransporteSoldados(
        estado, grafo, [1], 2, MedioTransporte.MOTOCICLETA
    )

    operacion_pie = ordenarTransporteSoldados(
        estado, grafo, [2], 2, MedioTransporte.PIE
    )

    # Both operations start at the same time.
    # The motorcycle destroys the only bridge.
    actualizarTransporteSoldados(estado, grafo, 1)

    assert puente.habilitado is False

    # The motorcycle arrives, but the walking operation has no route.
    assert operacion_moto.estado is EstadoOperacionTransporte.COMPLETADA
    assert operacion_pie.estado is EstadoOperacionTransporte.ESPERANDO

    assert operacion_pie.vertice_actual.id == base.id
    assert operacion_pie.arco_actual is None

    # The soldier remains in transit while waiting.
    assert estado.soldados[2].estado.value == "transito"
    assert torre.reservas == 1



def test_operacion_reanuda_cuando_se_restaura_el_puente():
    base = Vertice(1, 10, 10, TipoVertice.BASE)
    candidata = Vertice(
        2, 30, 10,
        TipoVertice.CANDIDATO_TORRE,
        radioVigilancia=10
    )

    puente = Puente(
        base, candidata,
        2, 1,
        resisMax=1,
        resisActual=1
    )

    grafo = Grafo(
        [base, candidata],
        [puente],
        Arco_elevado
    )

    torre = Torre(candidata, 2)

    soldados = {
        1: Soldado(1, EspecialidadSoldado.INFANTERIA, base),
        2: Soldado(2, EspecialidadSoldado.FRANCOTIRADOR, base)
    }

    estado = EstadoBatalla(
        torres={2: torre},
        soldados=soldados,
        convoy=None,
        helicopteros={},
        presupuesto=Presupuesto(1000),
        alpha=0.5,
        beta=0.1
    )

    operacion_moto = ordenarTransporteSoldados(
        estado, grafo, [1], 2, MedioTransporte.MOTOCICLETA
    )

    operacion_pie = ordenarTransporteSoldados(
        estado, grafo, [2], 2, MedioTransporte.PIE
    )

    # The motorcycle destroys the bridge.
    actualizarTransporteSoldados(estado, grafo, 1)

    assert puente.habilitado is False
    assert operacion_pie.estado is EstadoOperacionTransporte.ESPERANDO

    # Simulate the bridge being repaired.
    puente.resisActual = 1
    puente.habilitado = True

    # The waiting operation should find the route and complete it.
    actualizarTransporteSoldados(estado, grafo, 2)

    assert operacion_pie.estado is EstadoOperacionTransporte.COMPLETADA
    assert operacion_pie.vertice_actual.id == candidata.id

    assert estado.soldados[2].estado.value == "torre"
    assert estado.soldados[2] in torre.soldados_actuales

    assert torre.reservas == 0
