from src.structures.Arco import Arco
from decimal import Decimal

class Arco_elevado(Arco):
    def __init__(self, verticeA, verticeB, tPie: Decimal, tMoto: Decimal):
        super().__init__(verticeA, verticeB)
        self.tPie = tPie
        self.tMoto = tMoto
