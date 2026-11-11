import math
class Vertice:
    def __init__(self, id: int, posX: float, posY: float, tipo_vertice):
        if posX<=0 or posY<=0 or not math.isfinite(posX) or not math.isfinite(posY):
            raise ValueError("Coordenadas deben ser positivas")
        self._id = id
        self.posX = posX
        self.posY = posY
        self.tipo = tipo_vertice
    @property
    def id(self): 
        return self._id