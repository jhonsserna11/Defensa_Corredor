from src.structures.Vertice import Vertice
from src.structures.Arco import Arco

"""Implements an undirected graph using an adjacency list and manages vertices and edges."""
class Grafo:
    def __init__(self, vertices: list[Vertice], arcos: list[Arco], clase_arcos):
        ids = []
        for i in range(0, len(vertices)):
            if not isinstance(vertices[i], Vertice):
                raise ValueError("Todos los objetos de la lista vertices deben ser tipo Vertice")
            if vertices[i].id in ids:
                raise ValueError(f"El id del vertice en la posicion {i} está repetido")
            ids.append(vertices[i].id)
        for i in range(0, len(arcos)):
            if not isinstance(arcos[i], clase_arcos):
                raise ValueError(f"El arco en la posicion {i} no es de tipo {clase_arcos}")
            if arcos[i].vertices[0] not in vertices or arcos[i].vertices[1] not in vertices:
                raise ValueError(f"El arco en la posicion {i} conecta con un vertice que no existe")
        self.vertices = {
            vertice.id: vertice
            for vertice in vertices
        }
        self.arcos = arcos
        self.claseArcos = clase_arcos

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

    def obtenerVertice(self, id:int):
        if self.existeVertice(id):
            return self.vertices[id]
        raise ValueError(f"El vertice {id} no existe")

    def obtenerArco(self, id1: int, id2: int):
        if self.existeArco(id1, id2):
            return self.adyacencias[id1][id2]
        raise ValueError(f"no existe arco entre {id1} y {id2}")

    def obtenerVecinos(self, id:int):
        if self.existeVertice(id):
            return [self.vertices[idvertice] for idvertice in self.adyacencias[id].keys()]
        raise ValueError(f"El vértice con id {id} no existe en el grafo")

    def conexionesVertice(self, id:int):
        if self.existeVertice(id):
            return self.adyacencias[id].values()
        raise ValueError(f"El vertice con id {id} no existe en el grafo")

    def existeVertice(self, id:int):
        return id in self.vertices.keys() and id in self.adyacencias.keys()

    def existeArco(self, id1: int, id2: int):
        if self.existeVertice(id1) and self.existeVertice(id2):
            return id2 in self.adyacencias[id1].keys()
        raise ValueError(f"Ambas entradas deben ser ids de vertices existentes")

    def obtenerVertices(self):
        return [vertice for vertice in self.vertices.values()]
    
    def obtenerOrden(self):
        return len(self.obtenerVertices())

    def obtenerArcos(self):
        return [arco for arco in self.arcos]