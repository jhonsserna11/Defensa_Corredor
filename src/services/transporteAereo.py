import math

from src.domain.Helicoptero import Helicoptero
from src.domain.OperacionAerea import OperacionAerea
from src.domain.Soldado import EstadoSoldado

"""Validates and authorizes helicopter transportation operations."""
def ordenarTransporteAereo(
    estadoBatalla,
    grafoElevado,
    idBase,
    idsSoldados,
    idTorre,
    idHelicoptero
):
    if not isinstance(idsSoldados, (list, tuple)) or not idsSoldados:
        raise ValueError("Debe seleccionar al menos un soldado")

    if len(idsSoldados) > Helicoptero.CAPACIDAD_MAXIMA:
        raise ValueError("El helicóptero transporta máximo cuatro soldados")

    if len(set(idsSoldados)) != len(idsSoldados):
        raise ValueError("No se permiten soldados repetidos")

    base = grafoElevado.obtenerVertice(idBase)
    torre = estadoBatalla.torres.get(idTorre)

    if torre is None:
        raise ValueError("La torre seleccionada no está habilitada")

    if not grafoElevado.existeVertice(torre.vertice.id):
        raise ValueError("La posición de la torre no pertenece al grafo")

    if torre.obtener_espacios_disponibles() <= 0:
        raise ValueError(f"La torre {idTorre} esta llena y no puede recibir mas soldados")

    if torre.vertice.id == idBase:
        raise ValueError("La base no puede ser una torre de destino")

    soldados = []

    for idSoldado in idsSoldados:
        soldado = estadoBatalla.soldados.get(idSoldado)

        if soldado is None:
            raise ValueError(f"No existe el soldado {idSoldado}")

        if soldado.estado is not EstadoSoldado.BASE:
            raise ValueError(f"El soldado {idSoldado} no está en la base")

        if soldado.ubicacion_actual.id != idBase:
            raise ValueError(f"El soldado {idSoldado} no está en la base")

        if soldado.torre_asignada is not None:
            raise ValueError(f"El soldado {idSoldado} ya tiene una torre asignada")

        soldados.append(soldado)

    helicoptero = estadoBatalla.helicopteros.get(idHelicoptero)
    if helicoptero is None:
        raise ValueError("El helicóptero seleccionado no existe")
    if not helicoptero.disponible:
        raise ValueError("El helicóptero seleccionado está en vuelo")
    if helicoptero.usosRealizados >= helicoptero.usosMaximos:
        raise ValueError("El helicóptero agotó sus usos disponibles")
    if helicoptero is None:
        raise ValueError("No hay helicópteros disponibles")

    if estadoBatalla.presupuesto.saldo < helicoptero.costo:
        raise ValueError("Presupuesto insuficiente para el transporte aéreo")

    if not grafoElevado.existeVertice(helicoptero.ubicacion_actual.id):
        raise ValueError("La posición inicial del helicóptero no es válida")

    distancia = math.dist(
        (helicoptero.ubicacion_actual.posX, helicoptero.ubicacion_actual.posY),
        (base.posX, base.posY)
    )

    cantidad_reservada = min(
        len(soldados),
        torre.obtener_espacios_disponibles()
    )

    operacion = OperacionAerea(
        helicoptero,
        soldados,
        torre.vertice,
        base
    )

    # Reserve the initial destination before authorizing the flight.
    reservas_realizadas = 0
    soldados_reservados = []

    try:
        for _ in range(cantidad_reservada):
            torre.reservar_espacio()
            reservas_realizadas += 1

        for soldado in soldados:
            soldado.reservar_transporte_aereo()
            soldados_reservados.append(soldado)

        operacion.torre_reservada = torre
        operacion.soldados_reservados = soldados[:cantidad_reservada]

        estadoBatalla.presupuesto.gastar(helicoptero.costo)

    except Exception:
        for soldado in soldados_reservados:
            soldado.cancelar_reserva_aerea()

        for _ in range(reservas_realizadas):
            torre.liberar_reserva()

        raise

    operacion.tiempo_restante = distancia / helicoptero.velocidad
    operacion.origen_vuelo = helicoptero.ubicacion_actual
    operacion.destino_vuelo = base
    operacion.duracion_vuelo = operacion.tiempo_restante
    operacion.progreso_vuelo = 0.0

    helicoptero.disponible = False
    helicoptero.usosRealizados += 1

    estadoBatalla.operacionesAereas[helicoptero.id] = operacion

    return operacion
