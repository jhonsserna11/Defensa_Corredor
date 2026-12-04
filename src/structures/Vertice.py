
import math
from enum import Enum


class TipoVertice(Enum):
    BASE = "base"
    CANDIDATO_TORRE = "candidato_torre"
    TRANSITO = "transito"
    HELIPUERTO = "helipuerto"
    ENTRADA = "entrada"
    SALIDA = "salida"

"""Defines graph vertices, coordinates, types, and associated properties."""
class Vertice:
    def __init__(
        self,
        id: int,
        posX: float,
        posY: float,
        tipo_vertice: TipoVertice,
        radioVigilancia: float | None = None
    ):
        # Validate identifier
        if not isinstance(id, int) or isinstance(id, bool):
            raise TypeError("El identificador debe ser un entero")

        # Validate coordinates
        for coordenada in (posX, posY):
            if not isinstance(coordenada, (int, float)) or isinstance(coordenada, bool):
                raise TypeError("Las coordenadas deben ser numericas")

            if not math.isfinite(coordenada):
                raise ValueError("Las coordenadas deben ser finitas")
            if coordenada<0:
                raise ValueError(f"Las coordenadas del vertice {id} deben ser positivas")

        # Validate vertex type
        if not isinstance(tipo_vertice, TipoVertice):
            raise TypeError("El tipo de vertice debe pertenecer a TipoVertice")

        # Validate surveillance radius
        if tipo_vertice == TipoVertice.CANDIDATO_TORRE:
            if not isinstance(radioVigilancia, (int, float)) or isinstance(radioVigilancia, bool):
                raise TypeError("El radio de vigilancia debe ser numerico")

            if not math.isfinite(radioVigilancia) or radioVigilancia <= 0:
                raise ValueError("El radio de vigilancia debe ser positivo y finito")

        elif radioVigilancia is not None:
            raise ValueError("Solo los candidatos a torre pueden tener radio de vigilancia")

        self._id = id
        self.posX = posX
        self.posY = posY
        self.tipo = tipo_vertice
        self.radioVigilancia = radioVigilancia

    @property
    def id(self):
        return self._id
