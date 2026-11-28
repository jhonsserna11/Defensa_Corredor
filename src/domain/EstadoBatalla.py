
"""Stores the runtime state and entities of an active battle."""
class EstadoBatalla:
    def __init__(
        self,
        torres: dict,
        soldados: dict,
        convoy,
        helicopteros: dict,
        presupuesto,
    ):
        self.torres = torres
        self.soldados = soldados
        self.convoy = convoy
        self.helicopteros = helicopteros
        self.presupuesto = presupuesto

        self.tiempo = 0.0
        self.estado = "EN_CURSO"

        self.siguiente_id_soldado = 1

    def obtenerSiguienteIdDisponible(self):
        actual = self.siguiente_id_soldado
        self.siguiente_id_soldado += 1
        return actual
