from src.structures.Arco_elevado import Arco_elevado

"""Represents a destructible bridge with configurable resistance and reconstruction state."""
class Puente(Arco_elevado):
    def __init__(self, verticeA, verticeB, tPie, tMoto, resisMax: int, resisActual: int):
        if not isinstance(resisMax, int) or isinstance(resisMax, bool) or resisMax <= 0:
            raise ValueError("La resistencia maxima debe ser un entero positivo")

        if not isinstance(resisActual, int) or isinstance(resisActual, bool) or resisActual < 0:
            raise ValueError("La resistencia actual debe ser un entero no negativo")

        if resisActual > resisMax:
            raise ValueError("La resistencia actual no puede ser mayor que la máxima")

        super().__init__(verticeA, verticeB, tPie, tMoto)

        self.resisMax = resisMax
        self.resisActual = resisActual
        self.habilitado = resisActual > 0
        self.instante_destruccion = None

    def destruir(self, instante):
        if not self.habilitado:
            return False

        self.resisActual = 0
        self.habilitado = False
        self.instante_destruccion = instante
        return True

    def reconstruir(self):
        if self.habilitado:
            return False

        self.resisActual = self.resisMax
        self.habilitado = True
        self.instante_destruccion = None
        return True
