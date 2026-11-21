from typing import TYPE_CHECKING
from src.structures.Vertice import Vertice

if TYPE_CHECKING:
    from src.domain.Torre import Torre

import math
from enum import Enum

class EspecialidadSoldado(Enum):
    INFANTERIA = (100, 10, 5, 1)
    FRANCOTIRADOR = (300, 50, 20, 0.5)
    ARTILLERO = (500, 100, 15, 0.2)

    def __init__(self, costo, danio, alcance_base, frecuencia):
        self.costo = costo
        self.danio = danio
        self.alcance_base = alcance_base
        self.frecuencia = frecuencia
        
"""Represents a defensive unit with a specific specialization and deployment state."""
class EstadoSoldado(Enum):
    BASE = "base"
    TRANSITO = "transito"
    TORRE = "torre"


class Soldado():
    def __init__(self, id: int, especialidad: EspecialidadSoldado, ubicacion_actual: Vertice):
        if not isinstance(id, int) or isinstance(id, bool) or id<=0:
            raise ValueError("El id del soldado debe ser entero positivo")
        if not isinstance(especialidad, EspecialidadSoldado):
            raise ValueError(f"La especialidad del soldado {id} debe ser válida. (infanteria - francotirador - artillero)")
        if not isinstance(ubicacion_actual, Vertice):
            raise ValueError(f"La ubicacion_actual del soldado {id} debe ser de tipo Vertice")
        
        self.__id = id
        self.__especialidad = especialidad
        self.estado = EstadoSoldado.BASE
        self.torre_asignada = None
        self.ubicacion_actual = ubicacion_actual
        self.ultimo_ataque = None

    @property
    def id(self):
        return self.__id
    @property
    def especialidad(self):
        return self.__especialidad

    def iniciar_transito(self, torre: "Torre"):
        from src.domain.Torre import Torre
        if not isinstance(torre, Torre):
            raise ValueError(f"No se puede iniciar_transito del soldado {self.id} sin una torre tipo Torre")
        if self.estado is not EstadoSoldado.BASE:
            raise ValueError(f"Para iniciar el transito del soldado {self.id}, debe estar en la base")
        if self.torre_asignada is not None:
            raise ValueError(f"Para iniciar el transito del soldado {self.id} no puede tener torre_asignada anteriormente")
        self.torre_asignada = torre
        self.estado = EstadoSoldado.TRANSITO

    def llegar_a_torre(self):
        if self.estado is not EstadoSoldado.TRANSITO:
            raise ValueError(f"Para que el soldado {self.id} llegue a una torre debe estar en estado TRANSITO")
        if self.torre_asignada is None:
            raise ValueError(f"Para que el soldado {self.id} llegue a una torre debe tener una torre_asignada")
        self.estado = EstadoSoldado.TORRE
        self.ubicacion_actual = self.torre_asignada.vertice

    def registrar_ataque(self, instante: int|float):
        if self.estado is not EstadoSoldado.TORRE:
            raise ValueError(f"El soldado {self.id} no puede atacar si no está en una torre")
        if not isinstance(instante, (float, int)) or isinstance(instante, bool) or instante<0:
            raise ValueError(f"No se puede registrar_ataque del soldado {self.id} en un instante que no es numérico positivo.")
        if not math.isfinite(instante):
            raise ValueError(f"No se puede registrar_ataque del soldado {self.id} en un instante no finito")
        
        if self.ultimo_ataque is not None and instante < self.ultimo_ataque:
            raise ValueError(f"No se puede registrar ataque del soldado {self.id} porque el instante ingresado es menor que el ultimo registrado")
        self.ultimo_ataque = instante