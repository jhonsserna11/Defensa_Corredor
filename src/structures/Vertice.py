from decimal import Decimal

class Vertice:
    def __init__(self, id: int, posX: Decimal, posY: Decimal, tipo_vertice):
        if posX<0 or posY<0:
            raise ValueError("Coordenadas deben ser positivas")
        self.id = id
        self.posX = posX
        self.posY = posY
        self.tipo = tipo_vertice
