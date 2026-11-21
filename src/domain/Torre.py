
from src.structures.Vertice import Vertice, TipoVertice
from src.domain.Soldado import Soldado, EstadoSoldado

import math

"""Represents a defensive position that stores and manages assigned soldiers."""
class Torre:
    CAPACIDAD_MAXIMA = 3

    def __init__(self, vertice: Vertice, altura: float):
        if not isinstance(vertice, Vertice):
            raise ValueError("El vertice de la torre debe ser tipo Vertice")

        if vertice.tipo is not TipoVertice.CANDIDATO_TORRE:
            raise ValueError("No se puede construir una torre en un vertice que no sea candidato_torre")

        if (
            not isinstance(altura, (int, float))
            or isinstance(altura, bool)
            or altura < 0
            or not math.isfinite(altura)
        ):
            raise ValueError("La altura debe ser un numero finito no negativo")

        self.__vertice = vertice
        self.__altura = altura
        self.__soldados_actuales = []
        self.__reservas = 0

    @property
    def vertice(self):
        return self.__vertice

    @property
    def altura(self):
        return self.__altura

    @property
    def soldados_actuales(self):
        return self.__soldados_actuales.copy()

    @property
    def reservas(self):
        return self.__reservas

    def obtener_espacios_disponibles(self):
        return self.CAPACIDAD_MAXIMA - (
            len(self.__soldados_actuales) + self.__reservas
        )

    def reservar_espacio(self):
        if self.obtener_espacios_disponibles() <= 0:
            raise ValueError("La torre no tiene espacios disponibles")

        self.__reservas += 1

    def liberar_reserva(self):
        if self.__reservas <= 0:
            raise ValueError("La torre no tiene reservas para liberar")

        self.__reservas -= 1

    def agregar_soldado(self, soldado: Soldado):
        if not isinstance(soldado, Soldado):
            raise ValueError("El objeto debe ser de tipo Soldado")

        if soldado.estado is not EstadoSoldado.TORRE:
            raise ValueError("El soldado debe haber llegado a una torre")

        if soldado.torre_asignada is not self:
            raise ValueError("El soldado no tiene asignada esta torre")

        if any(actual.id == soldado.id for actual in self.__soldados_actuales):
            raise ValueError("El soldado ya pertenece a esta torre")

        if self.reservas<=0:
            raise ValueError("El soldado no puede agregarse a la torre porque no hay reservas")

        self.__soldados_actuales.append(soldado)
        self.__reservas -= 1
