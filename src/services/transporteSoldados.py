from src.domain.EstadoBatalla import EstadoBatalla
from src.domain.Soldado import Soldado, EstadoSoldado
from src.domain.Torre import Torre
from src.domain.medioTransporte import MedioTransporte
from src.domain.OperacionTransporte import OperacionTransporte

from src.structures.Grafo import Grafo
from src.structures.Vertice import TipoVertice

from src.algorithms.dijkstraSoldados import dijkstraSoldados

"""Validates and creates ground transport operations for soldiers."""
def ordenarTransporteSoldados(estadoBatalla: EstadoBatalla, grafoElevado: Grafo, idsSoldados: list[int], idTorre: int, medio: MedioTransporte):

    # Validate parameters
    if not isinstance(estadoBatalla, EstadoBatalla):
        raise ValueError("estadoBatalla debe ser de tipo EstadoBatalla")

    if not isinstance(grafoElevado, Grafo):
        raise ValueError("grafoElevado debe ser de tipo Grafo")

    if not isinstance(medio, MedioTransporte):
        raise ValueError("El medio de transporte no es válido")

    if not isinstance(idsSoldados, list) or not idsSoldados:
        raise ValueError("Debe seleccionar al menos un soldado")

    if any(not isinstance(id, int) or isinstance(id, bool) or id <= 0
           for id in idsSoldados):
        raise ValueError("Los identificadores deben ser enteros positivos")

    if len(set(idsSoldados)) != len(idsSoldados):
        raise ValueError("No se puede seleccionar un soldado varias veces")

    if not isinstance(idTorre, int) or isinstance(idTorre, bool) or idTorre <= 0:
        raise ValueError("El identificador de la torre no es válido")

    # Validate passenger count
    if medio is MedioTransporte.PIE and len(idsSoldados) != 1:
        raise ValueError("El transporte a pie permite exactamente un soldado")

    if medio is MedioTransporte.MOTOCICLETA and len(idsSoldados) not in (1, 2):
        raise ValueError("La motocicleta permite uno o dos soldados")

    # Retrieve soldiers
    soldados = []

    for id_soldado in idsSoldados:
        soldado = estadoBatalla.soldados.get(id_soldado)

        if not isinstance(soldado, Soldado):
            raise ValueError(f"No existe el soldado {id_soldado}")

        soldados.append(soldado)

    # Retrieve destination tower
    torre = estadoBatalla.torres.get(idTorre)

    if not isinstance(torre, Torre):
        raise ValueError("La torre destino no existe")

    # Validate soldiers' availability and location
    vertice_origen = soldados[0].ubicacion_actual

    if vertice_origen.tipo is not TipoVertice.BASE:
        raise ValueError("Los soldados deben encontrarse en la base")

    for soldado in soldados:
        if soldado.estado is not EstadoSoldado.BASE:
            raise ValueError(f"El soldado {soldado.id} no está disponible")

        if soldado.torre_asignada is not None:
            raise ValueError(f"El soldado {soldado.id} ya tiene una torre asignada")

        if soldado.ubicacion_actual.id != vertice_origen.id:
            raise ValueError("Todos los soldados deben estar en el mismo vértice")

    if torre.vertice.id == vertice_origen.id:
        raise ValueError("La torre destino no puede estar en la base")

    # Validate tower capacity
    if torre.obtener_espacios_disponibles() < len(soldados):
        raise ValueError("La torre no tiene capacidad suficiente")

    # Calculate route
    ruta, tiempo = dijkstraSoldados(
        grafoElevado,
        vertice_origen,
        torre.vertice,
        medio
    )

    if tiempo < 0 or not ruta:
        raise ValueError("No existe una ruta disponible hacia la torre")

    # Generate operation ID
    operaciones = estadoBatalla.operacionesTransporte
    id_operacion = max(operaciones.keys(), default=0) + 1

    # Create operation
    operacion = OperacionTransporte(
        id_operacion,
        soldados,
        medio,
        torre,
        ruta
    )

    # Reserve capacity and start transport
    reservas_realizadas = 0
    soldados_iniciados = []

    try:
        for _ in soldados:
            torre.reservar_espacio()
            reservas_realizadas += 1

        for soldado in soldados:
            soldado.iniciar_transito(torre)
            soldados_iniciados.append(soldado)

        operaciones[id_operacion] = operacion

    except Exception:
        # Roll back any partial changes
        for soldado in soldados_iniciados:
            soldado.estado = EstadoSoldado.BASE
            soldado.torre_asignada = None

        for _ in range(reservas_realizadas):
            torre.liberar_reserva()

        raise

    return operacion
