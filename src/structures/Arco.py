from src.structures.Vertice import Vertice

class Arco:
    def __init__(self, verticeA: Vertice, verticeB: Vertice):
        if verticeA.id == verticeB.id:
            raise ValueError(f"El arco no puede tener como extremos el mismo vertice")
        self.vertices = (verticeA, verticeB)