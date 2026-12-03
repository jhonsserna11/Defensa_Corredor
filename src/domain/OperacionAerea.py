from enum import Enum


class EstadoOperacionAerea(Enum):
    RECOGIENDO = "recogiendo"
    DISTRIBUYENDO = "distribuyendo"
    REGRESANDO = "regresando"
    FINALIZADA = "finalizada"

"""Represents an air transport operation and its current flight state."""
class OperacionAerea:
    def __init__(
        self,
        helicoptero,
        soldados,
        destino_inicial,
        base
    ):
        self.helicoptero = helicoptero
        self.soldados = list(soldados)
        self.destino = base
        self.destino_inicial = destino_inicial
        self.base = base

        self.estado = EstadoOperacionAerea.RECOGIENDO
        self.tiempo_restante = 0.0

        self.torres_visitadas = set()
        self.torre_reservada = None
        self.soldados_reservados = []

        self.origen_vuelo = helicoptero.ubicacion_actual
        self.destino_vuelo = base
        self.duracion_vuelo = 0.0
        self.progreso_vuelo = 0.0
