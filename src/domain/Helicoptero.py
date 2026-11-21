
from src.structures.Vertice import Vertice

import math

"""Represents an air transport unit used to deploy soldiers between locations."""
class Helicoptero:
    CAPACIDAD_MAXIMA = 4

    def __init__(self, id, velocidad, costo, usosMaximos, ubicacion_actual):
        if not isinstance(id, str) or not id.strip():
            raise ValueError("El id debe ser un string no vacio")

        if (
            not isinstance(velocidad, (int, float))
            or isinstance(velocidad, bool)
            or not math.isfinite(velocidad)
            or velocidad <= 0
        ):
            raise ValueError("La velocidad debe ser positiva y finita")

        if (
            not isinstance(costo, (int, float))
            or isinstance(costo, bool)
            or not math.isfinite(costo)
            or costo <= 0
        ):
            raise ValueError("El costo debe ser positivo y finito")

        if (
            not isinstance(usosMaximos, int)
            or isinstance(usosMaximos, bool)
            or usosMaximos <= 0
        ):
            raise ValueError("Los usos maximos deben ser enteros positivos")

        if not isinstance(ubicacion_actual, Vertice):
            raise ValueError("La ubicacion actual debe ser un Vertice")

        self.id = id
        self.velocidad = velocidad
        self.costo = costo
        self.usosMaximos = usosMaximos
        self.usosRealizados = 0
        self.ubicacion_actual = ubicacion_actual
        self.soldados_transportados = []
        self.disponible = True
