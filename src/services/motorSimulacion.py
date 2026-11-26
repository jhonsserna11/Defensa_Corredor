
import math


"""Coordinates the logical updates of an active battle."""
class MotorSimulacion:
    def __init__(self, escenario, estadoBatalla):
        if estadoBatalla.estado != "EN_CURSO":
            raise ValueError("El estado de batalla debe estar EN_CURSO")

        self.escenario = escenario
        self.estadoBatalla = estadoBatalla

    def actualizar(self, dt):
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
