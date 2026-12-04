
from enum import Enum
import math

class TipoMaquina(Enum):
    TANQUE = (200, 150)
    CAMION = (100, 100)
    SOLDADO = (50, 50)

    def __init__(self, vida_maxima, recompensa):
        self.vida_maxima = vida_maxima
        self.recompensa = recompensa

"""Defines enemy unit types, health attributes, damage handling, and elimination states."""
class Maquina:
    def __init__(self, id, tipo):
        if not isinstance(id, int) or isinstance(id, bool) or id <= 0:
            raise ValueError("El id de la maquina debe ser entero positivo")

        if not isinstance(tipo, TipoMaquina):
            raise ValueError("El tipo de maquina debe ser valido")

        self.id = id
        self.tipo = tipo
        self.vida_maxima = tipo.vida_maxima
        self.vida_actual = self.vida_maxima

    @property
    def eliminada(self):
        return self.vida_actual == 0

    def recibirDanio(self, danio):
        if (
            not isinstance(danio, (int, float))
            or isinstance(danio, bool)
            or not math.isfinite(danio)
            or danio < 0
        ):
            raise ValueError("El danio debe ser numerico, finito y no negativo")

        self.vida_actual = max(0, self.vida_actual - danio)

    def esta_viva(self):
        return self.vida_actual > 0
