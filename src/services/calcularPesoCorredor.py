from src.domain.EstadoBatalla import EstadoBatalla
from src.structures.Arco_laberinto import Arco_laberinto

from src.domain.Soldado import EspecialidadSoldado

import math

"""Calculates dynamic corridor weights based on travel time and potential damage from defensive soldiers."""
def calcularPesoCorredor(estadoActual: EstadoBatalla, corredor: Arco_laberinto):
    if not isinstance(estadoActual, EstadoBatalla):
        raise ValueError("El parametro estadoActual tiene que ser tipo EstadoBatalla")
    if not isinstance(corredor, Arco_laberinto):
        raise ValueError("El parametro corredor tiene que ser tipo Arco_laberinto")

    alpha = estadoActual.alpha
    beta = estadoActual.beta

    pInicio = (corredor.vertices[0].posX, corredor.vertices[0].posY)
    pFinal = (corredor.vertices[1].posX, corredor.vertices[1].posY)

    pMedio = ( ((pInicio[0] + pFinal[0])/2), ((pInicio[1] + pFinal[1])/2) )

    soldadosInicio = set()
    soldadosMedio = set()
    soldadosFinal = set()

    artilleros_seleccionados = set()

    danio_inicio, danio_medio, danio_final = 0, 0, 0

    for torre in estadoActual.torres.values():
        verticeTorre = torre.vertice
        pInicioATorre = math.sqrt(
            ((verticeTorre.posX - pInicio[0])**2) + ((verticeTorre.posY - pInicio[1])**2)
        )
        pMedioATorre = math.sqrt(
            ((verticeTorre.posX - pMedio[0])**2) + ((verticeTorre.posY - pMedio[1])**2)
        )
        pFinalATorre = math.sqrt(
            ((verticeTorre.posX - pFinal[0])**2) + ((verticeTorre.posY - pFinal[1])**2)
        )
        for soldado in torre.soldados_actuales:
            especialidad = soldado.especialidad
            R_efectivo = especialidad.alcance_base * (1 + (beta * torre.altura))

            if R_efectivo >= pInicioATorre:
                soldadosInicio.add(soldado)
            if R_efectivo >= pMedioATorre:
                soldadosMedio.add(soldado)
            if R_efectivo >= pFinalATorre:
                soldadosFinal.add(soldado)

    for soldado in soldadosInicio:
        if soldado not in artilleros_seleccionados:
            especialidad = soldado.especialidad
            di = especialidad.danio * especialidad.frecuencia
            danio_inicio += di
            if especialidad == EspecialidadSoldado.ARTILLERO:
                artilleros_seleccionados.add(soldado)
    for soldado in soldadosMedio:
        if soldado not in artilleros_seleccionados:
            especialidad = soldado.especialidad
            di = especialidad.danio * especialidad.frecuencia
            danio_medio += di
            if especialidad == EspecialidadSoldado.ARTILLERO:
                artilleros_seleccionados.add(soldado)
    for soldado in soldadosFinal:
        if soldado not in artilleros_seleccionados:
            especialidad = soldado.especialidad
            di = especialidad.danio * especialidad.frecuencia
            danio_final += di
            if especialidad == EspecialidadSoldado.ARTILLERO:
                artilleros_seleccionados.add(soldado)

    danio_prom = (danio_inicio + danio_medio + danio_final)/3
    tiempo = corredor.obtenerTiempoRecorrido()

    danio_potencial = danio_prom * tiempo

    peso = tiempo + alpha * danio_potencial
    return peso
