from src.structures.Arco_elevado import Arco_elevado

class Puente(Arco_elevado):
    def __init__(self, verticeA, verticeB, tPie, tMoto, resisMax: int, resisActual: int):
        super().__init__(verticeA, verticeB, tPie, tMoto)
        self.resisMax = resisMax
        self.resisActual = resisActual