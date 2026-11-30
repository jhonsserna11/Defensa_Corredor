
import math

from src.domain.Convoy import Convoy
from src.domain.EstadoBatalla import EstadoBatalla

from src.services.seleccionarSiguienteVertice import seleccionarSiguienteVertice
from src.services.actualizarTransporteSoldados import actualizarTransporteSoldados
from src.services.actualizarCombate import actualizarCombate

"""Coordinates the logical updates of an active battle."""

class MotorSimulacion:
    def __init__(self, escenario, estadoBatalla):
        if estadoBatalla.estado != "EN_CURSO":
            raise ValueError("El estado de batalla debe estar EN_CURSO")

        self.escenario = escenario
        self.estadoBatalla = estadoBatalla

        if not isinstance(estadoBatalla.convoy, Convoy):
            raise ValueError("El estado de batalla debe contener un convoy válido")

        self.grafoLaberinto = escenario.grafoLaberinto
        self.verticeSalida = self.grafoLaberinto.obtenerVertice(escenario.idSalida)

        self.grafoElevado = escenario.grafoElevado

    """ def actualizar(self, dt):
        if (
            not isinstance(dt, (int, float))
            or isinstance(dt, bool)
            or not math.isfinite(dt)
            or dt < 0
        ):
            raise ValueError("El tiempo transcurrido debe ser numérico, finito y no negativo")

        if self.estadoBatalla.estado != "EN_CURSO":
            return

        self.estadoBatalla.tiempo += dt
        self._actualizarConvoy(dt) """
    def actualizar(self, dt):
        if (not isinstance(dt, (int, float)) or isinstance(dt, bool) or not math.isfinite(dt) or dt < 0):
            raise ValueError("El tiempo transcurrido debe ser numérico, finito y no negativo")

        if self.estadoBatalla.estado != "EN_CURSO":
            return

        self.estadoBatalla.tiempo += dt

        # Update ground soldier transportation.
        actualizarTransporteSoldados(
            self.estadoBatalla,
            self.grafoElevado,
            dt
        )

        # Update Combat.
        actualizarCombate(self.estadoBatalla)

        # Update enemy convoy movement.
        self._actualizarConvoy(dt)

    def _actualizarConvoy(self, dt):
        convoy = self.estadoBatalla.convoy
        tiempo_restante = dt

        while True:
            if convoy.vertice_actual == self.verticeSalida:
                return

            if convoy.arco_actual is None:
                siguiente = seleccionarSiguienteVertice(
                    self.estadoBatalla,
                    self.grafoLaberinto,
                    convoy.vertice_actual,
                    convoy.vertice_anterior,
                    self.verticeSalida
                )

                arco = self.grafoLaberinto.obtenerArco(
                    convoy.vertice_actual.id,
                    siguiente.id
                )

                convoy.iniciar_tramo(siguiente, arco)

            if tiempo_restante <= 0:
                return

            llego, sobrante = convoy.avanzar_tramo(tiempo_restante)

            if not llego:
                return

            tiempo_restante = sobrante
