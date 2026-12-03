
"""Stores the runtime state and entities of an active battle."""
class EstadoBatalla:
    def __init__(self, torres: dict, soldados: dict, convoy, helicopteros: dict, presupuesto, alpha, beta):
        self.torres = torres
        self.soldados = soldados
        self.convoy = convoy
        self.helicopteros = helicopteros
        self.presupuesto = presupuesto

        self.tiempo = 0.0
        self.estado = "EN_CURSO"

        self.siguiente_id_soldado = 1
        self.alpha = alpha
        self.beta = beta

        self.operacionesTransporte = {}
        self.operacionesAereas = {}

        self.eventosCombate = []

    def obtenerSiguienteIdDisponible(self):
        actual = self.siguiente_id_soldado
        self.siguiente_id_soldado += 1
        return actual

    def registrarEventoCombate(self, evento):
        if not isinstance(evento, dict):
            raise ValueError("El evento de combate debe ser un diccionario")

        self.eventosCombate.append(evento)

    def consumirEventosCombate(self):
        eventos = self.eventosCombate.copy()
        self.eventosCombate.clear()
        return eventos
