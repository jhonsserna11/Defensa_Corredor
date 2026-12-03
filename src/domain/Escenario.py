from src.structures.Grafo import Grafo
from src.structures.Vertice import TipoVertice

import math

"""
Represents a loaded scenario.

Stores both graphs, the initial configuration, and the
information required to initialize a simulation.
"""
"""Stores the initial configuration, graphs, and parameters of a battle scenario."""
class Escenario():
    def __init__(self, nombre: str, grafoElevado: Grafo, grafoLaberinto: Grafo, configuracion: dict, idBase: int, idEntrada: int, idSalida: int, presupuestoInicial: float|int, unidadesEnemigas: dict, helicopteros: list, alturasTorres):
        if not isinstance(nombre, str):
            raise ValueError("El nombre del escenario debe ser tipo string")
        if not isinstance(grafoElevado, Grafo):
            raise ValueError("El grafo elevado debe ser tipo Grafo")
        if not isinstance(grafoLaberinto, Grafo):
            raise ValueError("El grafo laberinto debe ser tipo Grafo")
        if not isinstance(configuracion, dict):
            raise ValueError("La configuración debe ser tipo diccionario")
        
        if not isinstance(idBase, int) or isinstance(idBase, bool) or idBase<=0:
            raise ValueError("El id de la base debe ser entero positivo")
        if not grafoElevado.existeVertice(idBase):
            raise ValueError("El idbase no existe en el grafoElevado")
        if grafoElevado.obtenerVertice(idBase).tipo != TipoVertice.BASE:
            raise ValueError("El vertice con idBase tiene que ser tipo BASE")
        
        if not isinstance(idEntrada, int) or isinstance(idEntrada, bool) or idEntrada<=0:
            raise ValueError("El id de la entrada debe ser entero positivo")
        if not grafoLaberinto.existeVertice(idEntrada):
            raise ValueError("El idEntrada no existe en el grafoLaberinto")
        if grafoLaberinto.obtenerVertice(idEntrada).tipo != TipoVertice.ENTRADA:
            raise ValueError("El vertice con idEntrada tiene que ser tipo ENTRADA")
        
        if not isinstance(idSalida, int) or isinstance(idSalida, bool) or idSalida<=0:
            raise ValueError("El id de la salida debe ser entero positivo")
        if not grafoLaberinto.existeVertice(idSalida):
            raise ValueError("El idSalida no existe en el grafoLaberinto")
        if grafoLaberinto.obtenerVertice(idSalida).tipo != TipoVertice.SALIDA:
            raise ValueError("El vertice con idSalida tiene que ser tipo SALIDA")

        if idEntrada == idSalida:
            raise ValueError("El idEntrada no puede ser igual a idSalida")
        
        if not isinstance(presupuestoInicial, (float, int)) or isinstance(presupuestoInicial, bool) or not math.isfinite(presupuestoInicial) or presupuestoInicial<0:
            raise ValueError("El presupuesto inicial debe ser numérico positivo y finito")
        if not isinstance(unidadesEnemigas, dict):
            raise ValueError("Las unidades enemigas debe ser tipo diccionario")

        if not isinstance(helicopteros, list):
            raise ValueError("Helicopteros debe ser tipo lista")

        for altura in alturasTorres:
            if not isinstance(altura, (float, int)) or isinstance(altura, bool) or altura <=0 :
                raise ValueError("La altura de una torre debe ser numérica positiva")

        self.nombre = nombre
        self.grafoElevado = grafoElevado
        self.grafoLaberinto = grafoLaberinto

        self.idBase = idBase
        self.idEntrada = idEntrada
        self.idSalida = idSalida

        self.setAlpha(configuracion["alpha"])
        self.setK(configuracion["K"])
        self.setD0(configuracion["D0"])
        self.setPuenteTiempoReconstruccion(configuracion["puenteTiempoReconstruccion"])
        self.puentePersonalRequerido = configuracion["puentePersonalRequerido"]
        self.beta = configuracion["beta"]
        self.presupuestoInicial = presupuestoInicial

        self.unidadesEnemigas = unidadesEnemigas
        self.helicopteros = helicopteros
        self.alturasTorres = alturasTorres

    def setK(self, valor):
        if not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0:
            raise ValueError("K debe ser un entero positivo")
        self.k = valor

    def setD0(self, valor):
        if not isinstance(valor, (int, float)) or isinstance(valor, bool) or not math.isfinite(valor) or valor <= 0:
            raise ValueError("D0 debe ser un número positivo y finito")
        self.d0 = valor

    def setAlpha(self, valor):
        if not isinstance(valor, (int, float)) or isinstance(valor, bool) or not math.isfinite(valor) or valor < 0:
            raise ValueError("Alpha debe ser un número no negativo y finito")
        self.alpha = valor

    def setPuenteTiempoReconstruccion(self, valor):
        if not isinstance(valor, (int, float)) or isinstance(valor, bool) or not math.isfinite(valor) or valor <= 0:
            raise ValueError(
                "El tiempo de reconstrucción debe ser positivo y finito"
            )
        self.puenteTiempoReconstruccion = valor

    def _obtenerConfiguracionHelicoptero(self, idHelicoptero):
        for datos in self.helicopteros:
            if datos["id"] == idHelicoptero:
                return datos

        raise ValueError(f"No existe el helicóptero {idHelicoptero}")

    def setVelocidadHelicoptero(self, idHelicoptero, valor):
        if not isinstance(valor, (int, float)) or isinstance(valor, bool) or not math.isfinite(valor) or valor <= 0:
            raise ValueError("La velocidad debe ser positiva y finita")

        datos = self._obtenerConfiguracionHelicoptero(idHelicoptero)
        datos["velocidad"] = valor

    def setCostoHelicoptero(self, idHelicoptero, valor):
        if not isinstance(valor, (int, float)) or isinstance(valor, bool) or not math.isfinite(valor) or valor < 0:
            raise ValueError("El costo debe ser no negativo y finito")
        datos = self._obtenerConfiguracionHelicoptero(idHelicoptero)
        datos["costo"] = valor

    def setUsosMaximosHelicoptero(self, idHelicoptero, valor):
        if not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0:
            raise ValueError("Los usos máximos deben ser enteros positivos")
        datos = self._obtenerConfiguracionHelicoptero(idHelicoptero)
        datos["usosMaximos"] = valor