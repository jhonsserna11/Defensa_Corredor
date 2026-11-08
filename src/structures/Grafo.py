from src.structures.Vertice import Vertice
from src.structures.Arco import Arco

class Grafo:
    def __init__(self, vertices: list[Vertice], arcos: list[Arco], clase_arcos):
        ids = []
        for i in range(0, len(vertices)):
            """ if not isinstance(vertices[i], clase_vertices):
                raise ValueError(f"El vertice en la posicion {i} no es de tipo {clase_vertices}") """
            if vertices[i].id in ids:
                raise ValueError(f"El id del vertice en la posicion {i} está repetido")
            ids.append(vertices[i].id)
        for i in range(0, len(arcos)):
            if not isinstance(arcos[i], clase_arcos):
                raise ValueError(f"El arco en la posicion {i} no es de tipo {clase_arcos}")
            if arcos[i].vertices[0] not in vertices or arcos[i].vertices[1] not in vertices:
                raise ValueError(f"El arco en la posicion {i} conecta con un vertice que no existe")
        self.vertices = vertices
        self.arcos = arcos

        adyacencias = {
           vertice.id: {} for vertice in vertices
        }

        for arco in arcos:
            vertice1 = arco.vertices[0].id
            vertice2 = arco.vertices[1].id
            if vertice2 in adyacencias[vertice1]:
                raise ValueError(f"No se admiten arcos paralelos")
            adyacencias[vertice1][vertice2] = arco
            adyacencias[vertice2][vertice1] = arco

        self.adyacencias = adyacencias

        
