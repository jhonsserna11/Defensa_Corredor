from src.services.planificarPosicionesDefensivas import planificarPosicionesDefensivas
from src.services.iniciarBatalla import iniciarBatalla

from src.services.motorSimulacion import MotorSimulacion

from src.services.comprarSoldado import comprarSoldado

from src.services.transporteSoldados import ordenarTransporteSoldados
from src.domain.medioTransporte import MedioTransporte
from src.services.transporteAereo import ordenarTransporteAereo

"""Coordinates scenario planning, battle initialization, purchases, transportation, and simulation updates."""
class SimulacionControlador:

   def __init__(self, escenario):
      self.escenario = escenario
      self.grafoElevado = escenario.grafoElevado
      self.grafoLaberinto = escenario.grafoLaberinto

      self.arbolMinimo = None
      self.torresElegidas = None
      self.corredoresCubiertos = None

      self.planificacionRealizada = False

      self.estadoBatalla = None
      self.motor = None

   def calcularPlanificacion(self):
      """
      Calculates the defensive tower distribution and stores its results.
      """
      base = self.grafoElevado.obtenerVertice(self.escenario.idBase)

      arbolMinimo, torresElegidas, corredoresCubiertos = (
         planificarPosicionesDefensivas(
               self.grafoElevado,
               self.grafoLaberinto,
               base,
               self.escenario.k,
               self.escenario.d0
         )
      )

      self.arbolMinimo = arbolMinimo
      self.torresElegidas = torresElegidas
      self.corredoresCubiertos = corredoresCubiertos
      self.planificacionRealizada = True

   def iniciarBatalla(self):
      if not self.planificacionRealizada:
            raise RuntimeError("No se puede iniciar una batalla sin ejecutar la planeación primero.")

      if self.estadoBatalla is not None:
            raise RuntimeError("Error: La batalla ya ha sido inicializada.")

      estadoBatalla = iniciarBatalla(self.escenario, self.torresElegidas)

      self.estadoBatalla = estadoBatalla
      self.motor = MotorSimulacion(self.escenario, self.estadoBatalla)

   def comprar(self, cantidad:int, especialidad):
      if self.estadoBatalla is None:
        raise RuntimeError("La batalla no ha sido inicializada.")
      if self.estadoBatalla.estado != "EN_CURSO":
         raise RuntimeError("La batalla no está en curso.")
      soldados = comprarSoldado(self.escenario, self.estadoBatalla, cantidad, especialidad)
      return soldados

   def actualizar(self, dt):
      if self.motor is None:
         return
      self.motor.actualizar(dt)

   def ordenarTransporte(self, idsSoldados, idTorre, medio):
      if self.estadoBatalla is None:
         raise RuntimeError("La batalla no ha sido iniciada.")

      if self.estadoBatalla.estado != "EN_CURSO":
         raise RuntimeError("La batalla no está en curso.")

      return ordenarTransporteSoldados(
         self.estadoBatalla,
         self.grafoElevado,
         idsSoldados,
         idTorre,
         medio
      )
   
   def ordenarTransporteAereo(self, idsSoldados, idTorre, idHelicoptero):
      if self.estadoBatalla is None:
         raise RuntimeError("La batalla no ha sido iniciada.")

      if self.estadoBatalla.estado != "EN_CURSO":
         raise RuntimeError("La batalla no está en curso.")

      return ordenarTransporteAereo(
         self.estadoBatalla,
         self.grafoElevado,
         self.escenario.idBase,
         idsSoldados,
         idTorre,
         idHelicoptero
      )