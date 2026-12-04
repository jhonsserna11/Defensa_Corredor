from src.domain.EstadoBatalla import EstadoBatalla
from src.domain.Escenario import Escenario
from src.domain.Soldado import Soldado, EspecialidadSoldado

"""Handles soldier purchases, validates available funds, and registers new soldiers at the base."""
def comprarSoldado(escenario: Escenario, estadoActual: EstadoBatalla, cantidad: int, especialidad: EspecialidadSoldado|str):
    if not isinstance(escenario, Escenario):
        raise ValueError("el parametro escenario debe ser tipo Escenario")
    if not isinstance(cantidad, (int)) or isinstance(cantidad, bool) or cantidad<=0:
        raise ValueError("La cantidad a comprar debe ser entera positiva")
    if not isinstance(estadoActual, EstadoBatalla):
        raise ValueError("El parametro estadoActual tiene que ser tipo EstadoBatalla")
    if not isinstance(especialidad, EspecialidadSoldado):
        if not isinstance(especialidad, str):
            raise ValueError("El parametro especialidad debe ser tipo EspecialidadSoldado o str")
        try:
            tipoAComprar = EspecialidadSoldado[especialidad]
        except KeyError:
            raise ValueError("El parametro especialidad debe ser un tipo válido")
    else:
        tipoAComprar = especialidad

    costoTotal = tipoAComprar.costo * cantidad

    base = escenario.grafoElevado.obtenerVertice(escenario.idBase)

    if costoTotal > estadoActual.presupuesto.saldo:
        raise ValueError("La compra sobrepasa el presupuesto actual")

    soldados = []
    for i in range(cantidad):
        siguienteId = estadoActual.obtenerSiguienteIdDisponible()
        soldados.append(Soldado(siguienteId, tipoAComprar, base))

    estadoActual.presupuesto.gastar(costoTotal)
    for soldado in soldados:
        estadoActual.soldados[soldado.id] = soldado

    return soldados


    