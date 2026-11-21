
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
        self.estado = "PREPARACION"
