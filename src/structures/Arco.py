from src.structures.Vertice import Vertice

"""Represents an undirected connection between two vertices."""
class Arco:
    def __init__(self, verticeA: Vertice, verticeB: Vertice):
        if verticeA.id == verticeB.id:
            raise ValueError(f"El arco no puede tener como extremos el mismo vertice")
        self.vertices = (verticeA, verticeB)

    def conecta(self, verticeA: Vertice, verticeB: Vertice) -> bool:
        """Checks whether the arc connects two given vertices."""
        if not isinstance(verticeA, Vertice) or not isinstance(verticeB, Vertice):
            return False
        extremoA, extremoB = self.vertices
        return (extremoA.id == verticeA.id and extremoB.id == verticeB.id) or (extremoA.id == verticeB.id and extremoB.id == verticeA.id)