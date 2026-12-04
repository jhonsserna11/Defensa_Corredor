from src.structures.Arco import Arco
import math

"""Defines elevated graph edges with optional walking and motorcycle travel times."""
class Arco_elevado(Arco):
    def __init__(self, verticeA, verticeB, tPie: float|None, tMoto: float|None):
        if not isinstance(tPie, (float, int, type(None))) or not isinstance(tMoto, (float, int, type(None))) or isinstance(tPie, bool) or isinstance(tMoto, bool):
            raise TypeError("Los valores de tiempo a pie y en moto deben ser tipo float, int o None")
        
        if tPie is not None:
            if not math.isfinite(tPie):
                raise ValueError(f"El valor del tiempo a pie debe ser finito")
            if tPie<=0:
                raise ValueError(f"El valor del tiempo a pie debe ser positivo: {tPie}")
        if tMoto is not None:
            if not math.isfinite(tMoto):
                raise ValueError(f"El valor del tiempo en moto debe ser finito")
            if tMoto<=0:
                raise ValueError(f"El valor del tiempo en moto debe ser positivo: {tMoto}")
    
        super().__init__(verticeA, verticeB)
        self.tPie = tPie
        self.tMoto = tMoto
