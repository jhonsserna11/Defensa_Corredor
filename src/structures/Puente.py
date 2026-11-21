from src.structures.Arco_elevado import Arco_elevado

class Puente(Arco_elevado):
    def __init__(self, verticeA, verticeB, tPie, tMoto, resisMax: int, resisActual: int):
        if (not isinstance(resisMax, int) or isinstance(resisMax, bool) or resisMax <= 0):
            raise ValueError("La resistencia maxima debe ser un entero positivo")

        if (not isinstance(resisActual, int) or isinstance(resisActual, bool) or resisActual < 0):
            raise ValueError("La resistencia actual debe ser un entero no negativo")
        
        if resisMax<=0 or resisActual<0:
            raise ValueError(f"Los valores de resistencia maxima y actual deben ser positivas")
        if resisActual > resisMax:
            raise ValueError(f"La resistencia actual no puede ser mayor que la máxima")
        super().__init__(verticeA, verticeB, tPie, tMoto)
        self.resisMax = resisMax
        self.resisActual = resisActual

        self.habilitado = resisActual>0