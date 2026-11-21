
from src.domain.Maquina import Maquina
from src.structures.Vertice import Vertice
from src.structures.Arco_laberinto import Arco_laberinto

import math

"""Represents the enemy convoy and manages its shared movement state."""
class Convoy:
    def __init__(self, maquinas, vertice_actual):
        if not isinstance(maquinas, list):
            raise ValueError("Las maquinas deben proporcionarse en una lista")

        if not all(isinstance(maquina, Maquina) for maquina in maquinas):
            raise ValueError("Todos los elementos deben ser objetos Maquina")

        ids = [maquina.id for maquina in maquinas]
        if len(ids) != len(set(ids)):
            raise ValueError("No puede haber maquinas con ids repetidos")

        if not isinstance(vertice_actual, Vertice):
            raise ValueError("El vertice actual debe ser de tipo Vertice")

        self.maquinas = maquinas.copy()
        self.vertice_actual = vertice_actual
        self.vertice_anterior = None
        self.vertice_siguiente = None
        self.arco_actual = None
        self.tiempo_transcurrido = 0.0
