
import math

from src.domain.Convoy import Convoy
from src.domain.EstadoBatalla import EstadoBatalla

from src.services.seleccionarSiguienteVertice import seleccionarSiguienteVertice
from src.services.actualizarTransporteSoldados import actualizarTransporteSoldados
from src.services.actualizarCombate import actualizarCombate
from src.services.actualizarTransporteAereo import actualizarTransporteAereo

from src.structures.Puente import Puente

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
    
    def actualizar(self, dt):
        if (
            not isinstance(dt, (int, float))
            or isinstance(dt, bool)
            or not math.isfinite(dt)
            or dt < 0
        ):
            raise ValueError(
                "El tiempo transcurrido debe ser numérico, finito y no negativo"
            )

        if self.estadoBatalla.estado != "EN_CURSO":
            return

        LIMITE_TIEMPO = 300

        tiempo_restante = LIMITE_TIEMPO - self.estadoBatalla.tiempo
        dt_simulacion = min(dt, tiempo_restante)

        self.estadoBatalla.tiempo += dt_simulacion

        self._actualizarPuentes()

        # Update ground soldier transportation.
        actualizarTransporteSoldados(
            self.estadoBatalla,
            self.grafoElevado,
            dt_simulacion
        )
        # Update air transportation.
        actualizarTransporteAereo(
            self.estadoBatalla,
            self.grafoElevado,
            dt_simulacion
        )

        # Update combat.
        actualizarCombate(self.estadoBatalla)

        # Check victory by eliminating all enemies.
        maquinas_vivas = [
            maquina for maquina in self.estadoBatalla.convoy.maquinas
            if maquina.esta_viva()
        ]

        if not maquinas_vivas:
            self.estadoBatalla.estado = "VICTORIA"
            return

        # Update enemy convoy movement.
        self._actualizarConvoy(dt_simulacion)

        # Check victory by surviving the time limit.
        if (
            self.estadoBatalla.estado == "EN_CURSO"
            and self.estadoBatalla.tiempo >= LIMITE_TIEMPO
        ):
            self.estadoBatalla.estado = "VICTORIA"



    def _actualizarConvoy(self, dt):
        if self.estadoBatalla.estado != "EN_CURSO":
            return
        convoy = self.estadoBatalla.convoy
        tiempo_restante = dt

        while True:
            if convoy.vertice_actual == self.verticeSalida:
                convoy.ruta_actual.clear()
                self.estadoBatalla.estado = "DERROTA"
                return

            if convoy.arco_actual is None:
                siguiente, ruta = seleccionarSiguienteVertice(
                    self.estadoBatalla,
                    self.grafoLaberinto,
                    convoy.vertice_actual,
                    convoy.vertice_anterior,
                    self.verticeSalida
                )

                convoy.ruta_actual = ruta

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


    def _actualizarPuentes(self):
        """Rebuilds destroyed bridges once their reconstruction time has elapsed."""

        tiempo_actual = self.estadoBatalla.tiempo
        tiempo_reconstruccion = self.escenario.puenteTiempoReconstruccion

        for arco in self.grafoElevado.arcos:
            if not isinstance(arco, Puente):
                continue

            if arco.habilitado or arco.instante_destruccion is None:
                continue

            tiempo_transcurrido = (
                tiempo_actual - arco.instante_destruccion
            )

            if tiempo_transcurrido >= tiempo_reconstruccion:
                arco.reconstruir()
