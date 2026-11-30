from enum import Enum
import math

from src.domain.Soldado import Soldado, EstadoSoldado
from src.domain.Torre import Torre
from src.domain.medioTransporte import MedioTransporte
from src.structures.Vertice import Vertice


class EstadoOperacionTransporte(Enum):
    ACTIVA = "activa"
    ESPERANDO = "esperando"
    COMPLETADA = "completada"

"""Represents a ground transport operation for one or more soldiers."""

class OperacionTransporte:

    def __init__(
        self, id_operacion: int, soldados: list[Soldado], medio: MedioTransporte, torre_destino: Torre, ruta: list[Vertice]):
        # Validate operation ID
        if not isinstance(id_operacion, int) or isinstance(id_operacion, bool) or id_operacion <= 0:
            raise ValueError("El ID de la operación debe ser un entero positivo")

        # Validate transport medium
        if not isinstance(medio, MedioTransporte):
            raise ValueError("El medio de transporte no es válido")

        # Validate destination
        if not isinstance(torre_destino, Torre):
            raise ValueError("El destino debe ser una torre válida")

        # Validate soldiers collection
        if not isinstance(soldados, list) or not soldados:
            raise ValueError("La operación debe contener al menos un soldado")

        if any(not isinstance(soldado, Soldado) for soldado in soldados):
            raise ValueError("Todos los elementos deben ser soldados válidos")

        # Validate number of passengers according to transport medium
        if medio == MedioTransporte.PIE and len(soldados) != 1:
            raise ValueError("El transporte a pie permite exactamente un soldado")

        if medio == MedioTransporte.MOTOCICLETA and len(soldados) not in (1, 2):
            raise ValueError("La motocicleta permite uno o dos soldados")

        # All soldiers must be available and at the same vertex
        vertice_origen = soldados[0].ubicacion_actual

        for soldado in soldados:
            if soldado.estado is not EstadoSoldado.BASE:
                raise ValueError("Todos los soldados deben estar disponibles en la base")

            if soldado.ubicacion_actual.id != vertice_origen.id:
                raise ValueError("Todos los soldados deben estar en el mismo vértice")

        # Validate route
        if not isinstance(ruta, list) or not ruta:
            raise ValueError("La ruta de transporte no puede estar vacía")

        if any(not isinstance(vertice, Vertice) for vertice in ruta):
            raise ValueError("La ruta contiene vértices no válidos")

        if ruta[-1].id != torre_destino.vertice.id:
            raise ValueError("La ruta debe terminar en el vértice de la torre destino")

        if any(vertice.id == vertice_origen.id for vertice in ruta):
            raise ValueError("La ruta no debe incluir nuevamente el vértice de origen")

        self.id = id_operacion
        self.soldados = soldados.copy()
        self.medio = medio

        self.vertice_origen = vertice_origen
        self.vertice_actual = vertice_origen
        self.torre_destino = torre_destino

        # Dijkstra returns a route without the origin vertex
        self.ruta = ruta.copy()
        self.indice_ruta = 0

        # Current edge and elapsed time within that edge
        self.arco_actual = None
        self.tiempo_transcurrido_arco = 0.0

        self.estado = EstadoOperacionTransporte.ACTIVA

    def obtener_siguiente_vertice(self):
        if self.indice_ruta >= len(self.ruta):
            return None

        return self.ruta[self.indice_ruta]

    
    def iniciar_tramo(self, arco):
        """Starts the next segment of the transport operation."""

        if self.estado is not EstadoOperacionTransporte.ACTIVA:
            raise ValueError("La operación no está activa")

        if self.arco_actual is not None:
            raise ValueError("La operación ya tiene un tramo en ejecución")

        siguiente = self.obtener_siguiente_vertice()

        if siguiente is None:
            raise ValueError("No existe un siguiente vértice en la ruta")

        if not arco.conecta(self.vertice_actual, siguiente):
            raise ValueError("El arco no conecta los vértices del tramo actual")

        if self.medio == MedioTransporte.PIE:
            tiempo = arco.tPie
        else:
            tiempo = arco.tMoto

        if tiempo is None:
            raise ValueError("El arco no permite el medio de transporte seleccionado")

        self.arco_actual = arco
        self.tiempo_transcurrido_arco = 0.0

    def registrar_tiempo(self, dt: float):
        if not isinstance(dt, (int, float)) or isinstance(dt, bool):
            raise ValueError("El tiempo debe ser numérico")

        if not math.isfinite(dt) or dt < 0:
            raise ValueError("El tiempo debe ser finito y no negativo")

        if self.estado is not EstadoOperacionTransporte.ACTIVA:
            raise ValueError("La operación no está activa")

        if self.arco_actual is None:
            raise ValueError("No hay un tramo en ejecución")

        self.tiempo_transcurrido_arco += dt

    
    def completar_tramo(self):
        """Completes the current segment and updates soldiers' positions."""
        if self.estado is not EstadoOperacionTransporte.ACTIVA:
            raise ValueError("La operación no está activa")
        if self.arco_actual is None:
            raise ValueError("No hay un tramo que completar")

        siguiente = self.obtener_siguiente_vertice()

        if siguiente is None:
            raise ValueError("No existe un siguiente vértice en la ruta")

        self.vertice_actual = siguiente

        for soldado in self.soldados:
            soldado.ubicacion_actual = siguiente

        self.indice_ruta += 1

        self.arco_actual = None
        self.tiempo_transcurrido_arco = 0.0
    
    def esperar(self):
        """Places the operation in a waiting state at its current vertex."""

        if self.arco_actual is not None:
            raise ValueError("No se puede esperar mientras se atraviesa un tramo")

        self.estado = EstadoOperacionTransporte.ESPERANDO
        self.ruta = []
        self.indice_ruta = 0

    def actualizar_ruta(self, nueva_ruta: list[Vertice]):
        """Updates the remaining route after a connectivity change."""

        if self.arco_actual is not None:
            raise ValueError("No se puede cambiar la ruta durante un tramo")

        if self.estado is EstadoOperacionTransporte.COMPLETADA:
            raise ValueError("La operación ya está completada")

        if not isinstance(nueva_ruta, list):
            raise ValueError("La nueva ruta debe ser una lista")

        if any(not isinstance(v, Vertice) for v in nueva_ruta):
            raise ValueError("La nueva ruta contiene vértices no válidos")

        if not nueva_ruta:
            self.esperar()
            return

        if nueva_ruta[-1].id != self.torre_destino.vertice.id:
            raise ValueError("La nueva ruta debe terminar en la torre destino")

        if nueva_ruta[0].id == self.vertice_actual.id:
            raise ValueError("La ruta no debe incluir el vértice actual")

        self.ruta = nueva_ruta.copy()
        self.indice_ruta = 0
        self.estado = EstadoOperacionTransporte.ACTIVA

    
    def finalizar(self):
        """Marks all soldiers as arrived at their destination tower."""

        if self.estado is not EstadoOperacionTransporte.ACTIVA:
            raise ValueError("La operación no está activa")

        if self.arco_actual is not None:
            raise ValueError("Todavía existe un tramo en ejecución")

        if self.vertice_actual.id != self.torre_destino.vertice.id:
            raise ValueError("Los soldados todavía no han llegado a la torre")

        if self.indice_ruta != len(self.ruta):
            raise ValueError("El recorrido todavía no ha finalizado")

        for soldado in self.soldados:
            soldado.llegar_a_torre()
            self.torre_destino.agregar_soldado(soldado)

        self.estado = EstadoOperacionTransporte.COMPLETADA

