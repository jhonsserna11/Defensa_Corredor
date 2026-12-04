from src.structures.Grafo import Grafo
from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Arco_laberinto import Arco_laberinto
from src.algorithms.recorridosGrafo import BFS

"""Builds and validates the elevated and maze graphs, including their required special vertices and connectivity."""
def construirGrafos(verticesElevado: list[Vertice], arcosElevado: list[Arco_elevado], verticesLaberinto: list[Vertice], arcosLaberinto: list[Arco_laberinto]):
    base = None
    entrada = None
    salida = None

    for vertice in verticesElevado:
        if vertice.tipo == TipoVertice.BASE:
            if base is not None:
                raise ValueError("Error al crear grafo elevado: solo puede existir una BASE")
            else:
                base = vertice.id
        elif vertice.tipo != TipoVertice.CANDIDATO_TORRE and vertice.tipo != TipoVertice.HELIPUERTO and vertice.tipo != TipoVertice.TRANSITO:
            raise ValueError("Error al crear grafo elevado: Los vertices del grafo elevado solo pueden ser tipo BASE, CANDIDATO_TORRE, HELIPUERTO o TRANSITO")

    for vertice in verticesLaberinto:
        if vertice.tipo == TipoVertice.ENTRADA:
            if entrada is not None:
                raise ValueError("Error al crear grafo laberinto: solo puede existir una ENTRADA")
            else:
                entrada = vertice.id
        elif vertice.tipo == TipoVertice.SALIDA:
            if salida is not None:
                raise ValueError("Error al crear grafo laberinto: solo puede existir una SALIDA")
            else:
                salida = vertice.id
        elif vertice.tipo != TipoVertice.TRANSITO:
            raise ValueError("Error al crear grafo laberinto: Los vertices del grafo laberinto solo pueden ser tipo ENTRADA, SALIDA o TRANSITO")

    if base is not None and entrada is not None and salida is not None:
        grafoElevado = Grafo(verticesElevado, arcosElevado, Arco_elevado)
        grafoLaberinto = Grafo(verticesLaberinto, arcosLaberinto, Arco_laberinto)

        conectadosLaberinto = BFS(grafoLaberinto, entrada)
        if salida not in conectadosLaberinto:
            raise ValueError("Error al crear grafo laberinto: Debe existir al menos un camino de ENTRADA a SALIDA")
    else:
        if base is None:
            raise ValueError("Error al crear grafo elevado: el grafo tiene que tener una BASE")
        else:
            raise ValueError("Error al crear grafo laberinto: el grafo tiene que tener una ENTRADA y una SALIDA")

    return grafoElevado, grafoLaberinto