from src.structures.Arco import Arco
import math

"""Defines maze edges with length, traversal speed, and travel time calculations."""
class Arco_laberinto(Arco):
    def __init__(self, verticeA, verticeB, longitud: float|int, velocidad: float|int):
        if not isinstance(longitud, (float, int)) or isinstance(longitud, bool) or not isinstance(velocidad, (float, int)) or isinstance(velocidad, bool):
            raise TypeError(f"Longitud y velocidad deben ser tipo float o int")
        if isinstance(longitud, float) and not math.isfinite(longitud) or isinstance(velocidad, float) and not math.isfinite(velocidad):
              raise ValueError(f"Longitud y velocidad deben ser finitas")
        if longitud<=0 or velocidad<=0:
                    raise ValueError(f"La longitud y velocidad del arco entre {verticeA} y {verticeB} deben ser positivas")
        super().__init__(verticeA, verticeB)
        self.longitud = longitud
        self.velocidad = velocidad

    def obtenerTiempoRecorrido(self):
        return self.longitud/self.velocidad
