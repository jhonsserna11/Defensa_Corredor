import math

from src.domain.EstadoBatalla import EstadoBatalla
from src.domain.OperacionTransporte import (
    EstadoOperacionTransporte,
)
from src.domain.medioTransporte import MedioTransporte

from src.structures.Grafo import Grafo
from src.structures.Puente import Puente

from src.algorithms.dijkstraSoldados import dijkstraSoldados


EPSILON = 1e-9


"""Updates ground transport operations and their movement through the elevated graph."""
def _recalcularRuta(operacion, grafoElevado):
    """Recalculates the remaining route from the operation's current vertex."""

    ruta, tiempo = dijkstraSoldados(
        grafoElevado,
        operacion.vertice_actual,
        operacion.torre_destino.vertice,
        operacion.medio
    )

    if (
        not ruta
        or tiempo < 0
    ):
        if (
            operacion.vertice_actual.id
            == operacion.torre_destino.vertice.id
        ):
            operacion.finalizar()
        else:
            operacion.esperar()

        return False

    operacion.actualizar_ruta(ruta)
    return True


def _obtenerTiempoTramo(operacion, arco):
    """Returns the traversal time for the operation's transport medium."""

    if operacion.medio == MedioTransporte.PIE:
        return arco.tPie

    return arco.tMoto


def _desgastarPuente(operacion, arco, instante):
    """Reduces bridge resistance after a motorcycle completes its crossing."""
    if (
        operacion.medio is MedioTransporte.MOTOCICLETA
        and isinstance(arco, Puente)
        and arco.habilitado
    ):
        arco.resisActual -= 1

        if arco.resisActual <= 0:
            arco.destruir(instante)

def actualizarTransporteSoldados(
    estadoBatalla: EstadoBatalla,
    grafoElevado: Grafo,
    dt: float
):
    """Advances every registered ground transport operation."""

    if not isinstance(estadoBatalla, EstadoBatalla):
        raise ValueError("El estado de batalla no es válido")

    if not isinstance(grafoElevado, Grafo):
        raise ValueError("El grafo elevado no es válido")

    if (
        not isinstance(dt, (int, float))
        or isinstance(dt, bool)
        or not math.isfinite(dt)
        or dt < 0
    ):
        raise ValueError("dt debe ser un número finito y no negativo")

    for operacion in list(estadoBatalla.operacionesTransporte.values()):

        if operacion.estado is EstadoOperacionTransporte.COMPLETADA:
            continue

        # A waiting operation tries to find a route again.
        if operacion.estado is EstadoOperacionTransporte.ESPERANDO:
            if not _recalcularRuta(operacion, grafoElevado):
                continue

        # The operation may already be at its destination.
        if (
            operacion.arco_actual is None
            and operacion.vertice_actual.id
            == operacion.torre_destino.vertice.id
        ):
            operacion.finalizar()
            continue

        tiempo_restante = float(dt)

        while tiempo_restante > EPSILON:

            # Start the next segment when there is no active one.
            if operacion.arco_actual is None:

                siguiente = operacion.obtener_siguiente_vertice()

                if siguiente is None:
                    if (
                        operacion.vertice_actual.id
                        == operacion.torre_destino.vertice.id
                    ):
                        operacion.finalizar()
                    else:
                        _recalcularRuta(operacion, grafoElevado)

                    break

                arco = grafoElevado.obtenerArco(
                    operacion.vertice_actual.id,
                    siguiente.id
                )

                # A missing or disabled arc requires a new route.
                if arco is None or (
                    isinstance(arco, Puente)
                    and not arco.habilitado
                ):
                    if not _recalcularRuta(operacion, grafoElevado):
                        break

                    continue

                operacion.iniciar_tramo(arco)

            # The current segment can finish even if its bridge
            # becomes disabled after the crossing has started.
            arco_actual = operacion.arco_actual
            duracion_tramo = _obtenerTiempoTramo(
                operacion,
                arco_actual
            )

            tiempo_pendiente = (
                duracion_tramo
                - operacion.tiempo_transcurrido_arco
            )

            # Complete a segment if its required time has elapsed.
            if tiempo_pendiente <= EPSILON:
                _desgastarPuente(operacion, arco_actual, estadoBatalla.tiempo - tiempo_restante)
                operacion.completar_tramo()

                if (
                    operacion.vertice_actual.id
                    == operacion.torre_destino.vertice.id
                ):
                    operacion.finalizar()
                    break

                continue

            # Consume only the time needed for this segment.
            tiempo_consumido = min(
                tiempo_restante,
                tiempo_pendiente
            )

            operacion.registrar_tiempo(tiempo_consumido)
            tiempo_restante -= tiempo_consumido

            # Complete the segment if enough time has accumulated.
            if (
                operacion.tiempo_transcurrido_arco + EPSILON
                >= duracion_tramo
            ):
                _desgastarPuente(operacion, arco_actual, estadoBatalla.tiempo - tiempo_restante)
                operacion.completar_tramo()

                if (
                    operacion.vertice_actual.id
                    == operacion.torre_destino.vertice.id
                ):
                    operacion.finalizar()
                    break
