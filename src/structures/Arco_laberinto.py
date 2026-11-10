from src.structures.Arco import Arco
from decimal import Decimal

class Arco_laberinto(Arco):
    def __init__(self, verticeA, verticeB, longitud: Decimal, velocidad: Decimal):
        if longitud<=0 or velocidad<=0:
            raise ValueError(f"La longitud y velocidad del arco entre {verticeA} y {verticeB} deben ser positivas")
        super().__init__(verticeA, verticeB)
        self.longitud = longitud
        self.velocidad = velocidad
