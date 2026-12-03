import math

from src.domain.OperacionAerea import EstadoOperacionAerea
from src.domain.Soldado import EstadoSoldado

"""Advances helicopter flights and distributes transported soldiers."""

def _distancia(origen, destino):
    return math.dist(
        (origen.posX, origen.posY),
        (destino.posX, destino.posY)
    )


def _iniciarVuelo(operacion, destino):
    helicoptero = operacion.helicoptero

    operacion.origen_vuelo = helicoptero.ubicacion_actual
    operacion.destino_vuelo = destino
    operacion.destino = destino

    distancia = _distancia(
        operacion.origen_vuelo,
        destino
    )

    operacion.duracion_vuelo = distancia / helicoptero.velocidad
    operacion.tiempo_restante = operacion.duracion_vuelo
    operacion.progreso_vuelo = 0.0

def _reservarDestino(operacion, torre):
    cantidad = min(
        len(operacion.soldados),
        torre.obtener_espacios_disponibles()
    )

    if cantidad <= 0:
        return False

    reservados = operacion.soldados[:cantidad]
    reservas_realizadas = 0
    soldados_asignados = []

    try:
        for _ in range(cantidad):
            torre.reservar_espacio()
            reservas_realizadas += 1

        for soldado in reservados:
            soldado.asignar_torre_aerea(torre)
            soldados_asignados.append(soldado)

    except Exception:
        for soldado in soldados_asignados:
            soldado.torre_asignada = None

        for _ in range(reservas_realizadas):
            torre.liberar_reserva()

        raise

    operacion.torre_reservada = torre
    operacion.soldados_reservados = reservados

    return True


def _seleccionarSiguienteTorre(estadoBatalla, operacion):
    origen = operacion.helicoptero.ubicacion_actual

    candidatas = sorted(
        estadoBatalla.torres.values(),
        key=lambda torre: (
            _distancia(origen, torre.vertice),
            torre.vertice.id
        )
    )

    for torre in candidatas:
        if torre.vertice.id in operacion.torres_visitadas:
            continue

        if _reservarDestino(operacion, torre):
            return torre

    return None


def _recogerSoldados(operacion):
    helicoptero = operacion.helicoptero

    for soldado in operacion.soldados:
        soldado.abordar_helicoptero()

    if operacion.torre_reservada is not None:
        for soldado in operacion.soldados_reservados:
            soldado.asignar_torre_aerea(operacion.torre_reservada)

    helicoptero.soldados_transportados = list(operacion.soldados)

    operacion.estado = EstadoOperacionAerea.DISTRIBUYENDO

    _iniciarVuelo(operacion, operacion.destino_inicial)


def _descargar(operacion):
    torre = operacion.torre_reservada

    if torre is None:
        return

    for soldado in operacion.soldados_reservados:
        soldado.llegar_a_torre_aerea()
        torre.agregar_soldado(soldado)
        operacion.soldados.remove(soldado)

    helicoptero = operacion.helicoptero

    helicoptero.soldados_transportados = list(operacion.soldados)

    operacion.torres_visitadas.add(torre.vertice.id)
    operacion.torre_reservada = None
    operacion.soldados_reservados = []


def _devolverPasajeros(operacion):
    helicoptero = operacion.helicoptero

    for soldado in operacion.soldados:
        if soldado.estado is EstadoSoldado.AEREO:
            soldado.regresar_a_base_aerea(operacion.base)

    operacion.soldados.clear()
    helicoptero.soldados_transportados.clear()


def _finalizarOperacion(estadoBatalla, operacion):
    helicoptero = operacion.helicoptero

    helicoptero.disponible = True
    helicoptero.soldados_transportados.clear()

    operacion.estado = EstadoOperacionAerea.FINALIZADA

    estadoBatalla.operacionesAereas.pop(helicoptero.id, None)


def actualizarTransporteAereo(
    estadoBatalla,
    grafoElevado,
    dt
):
    for operacion in list(estadoBatalla.operacionesAereas.values()):
        tiempo_restante = dt

        while True:
            if operacion.tiempo_restante > tiempo_restante:
                operacion.tiempo_restante -= tiempo_restante

                if operacion.duracion_vuelo > 0:
                    operacion.progreso_vuelo = (
                        1 - operacion.tiempo_restante / operacion.duracion_vuelo
                    )
                break

            tiempo_restante -= operacion.tiempo_restante

            helicoptero = operacion.helicoptero
            helicoptero.ubicacion_actual = operacion.destino
            operacion.progreso_vuelo = 1.0
            helicoptero.ubicacion_actual = operacion.destino

            if operacion.estado is EstadoOperacionAerea.RECOGIENDO:
                _recogerSoldados(operacion)

            elif operacion.estado is EstadoOperacionAerea.DISTRIBUYENDO:
                _descargar(operacion)

                if not operacion.soldados:
                    _finalizarOperacion(estadoBatalla, operacion)
                    break

                siguiente = _seleccionarSiguienteTorre(
                    estadoBatalla,
                    operacion
                )

                if siguiente is None:
                    operacion.estado = EstadoOperacionAerea.REGRESANDO
                    _iniciarVuelo(operacion, operacion.base)

                else:
                    _iniciarVuelo(operacion, siguiente.vertice)

            elif operacion.estado is EstadoOperacionAerea.REGRESANDO:
                _devolverPasajeros(operacion)
                _finalizarOperacion(estadoBatalla, operacion)
                break

            if tiempo_restante <= 0:
                break
