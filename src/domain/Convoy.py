import math

from src.domain.Maquina import Maquina
from src.structures.Vertice import Vertice
from src.structures.Arco_laberinto import Arco_laberinto

"""Represents the enemy convoy and manages its movement between maze vertices."""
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

        self.ruta_actual = []

    def iniciar_tramo(self, siguiente: Vertice, arco: Arco_laberinto):
        if self.arco_actual is not None or self.vertice_siguiente is not None:
            raise ValueError("El convoy ya esta recorriendo un tramo")

        if not isinstance(siguiente, Vertice):
            raise ValueError("El siguiente vertice debe ser de tipo Vertice")

        if not isinstance(arco, Arco_laberinto):
            raise ValueError("El arco debe ser de tipo Arco_laberinto")

        ids_arco = {vertice.id for vertice in arco.vertices}

        if self.vertice_actual.id not in ids_arco or siguiente.id not in ids_arco:
            raise ValueError("El arco no conecta el vertice actual con el siguiente")

        self.vertice_siguiente = siguiente
        self.arco_actual = arco
        self.tiempo_transcurrido = 0.0

    def avanzar_tramo(self, dt):
        if not isinstance(dt, (int, float)) or isinstance(dt, bool) or not math.isfinite(dt) or dt < 0:
            raise ValueError("El tiempo transcurrido debe ser numerico, finito y no negativo")

        if self.arco_actual is None or self.vertice_siguiente is None:
            raise ValueError("El convoy no esta recorriendo ningun tramo")

        tiempo_total = self.arco_actual.obtenerTiempoRecorrido()
        tiempo_restante = tiempo_total - self.tiempo_transcurrido

        if dt < tiempo_restante:
            self.tiempo_transcurrido += dt
            return False, 0.0

        tiempo_sobrante = dt - tiempo_restante

        self.vertice_anterior = self.vertice_actual
        self.vertice_actual = self.vertice_siguiente

        self.vertice_siguiente = None
        self.arco_actual = None
        self.tiempo_transcurrido = 0.0

        return True, tiempo_sobrante

    def obtenerPosicionInterpolada(self):
        if self.arco_actual is None or self.vertice_siguiente is None:
            return self.vertice_actual.posX, self.vertice_actual.posY

        tiempo_total = self.arco_actual.obtenerTiempoRecorrido()
        proporcion = self.tiempo_transcurrido / tiempo_total

        x = self.vertice_actual.posX + (self.vertice_siguiente.posX - self.vertice_actual.posX) * proporcion

        y = self.vertice_actual.posY + (self.vertice_siguiente.posY - self.vertice_actual.posY) * proporcion

        return x, y
