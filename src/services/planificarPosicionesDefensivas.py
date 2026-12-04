from src.structures.Grafo import Grafo
from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_laberinto import Arco_laberinto
from src.structures.Arco_elevado import Arco_elevado
from src.algorithms.Primm import primm
from src.algorithms.obtenerCorredoresVigilados import obtenerCorredoresVigilados
from src.algorithms.calcularTiemposMST import calcularTiemposMST

import math

"""Plans defensive tower positions using minimum spanning trees and greedy corridor coverage."""
def planificarPosicionesDefensivas(grafoElevado: Grafo, grafoLaberinto: Grafo, base:Vertice, K: int, D0: float):
    if not grafoElevado.claseArcos == Arco_elevado:
        raise TypeError(f"El grafo {grafoElevado} debe ser tipo elevado")
    if not grafoLaberinto.claseArcos == Arco_laberinto:
            raise TypeError(f"El grafo {grafoLaberinto} debe ser tipo laberinto")
    if not base.tipo == TipoVertice.BASE:
        raise TypeError(f"El parametro base debe ser el vértice BASE del grafo")
    if not grafoElevado.existeVertice(base.id):
        raise ValueError(f"El parametro base ({base}) no existe dentro del grafo elevado")
    if base is not grafoElevado.obtenerVertice(base.id):
        raise ValueError(f"el parametro base ({base}) no coincide con la base del grafo elevado")
    if not isinstance(K, int) or isinstance(K, bool):
        raise ValueError(f"El parametro K debe ser entero positivo")
    if K<=0:
        raise ValueError(f"El parametro K ({K}) debe ser positivo")

    if not isinstance(D0, (float, int)) or isinstance(D0, bool):
        raise ValueError(f"El parametro D0 debe ser numérico")
    if not math.isfinite(D0):
        raise ValueError(f"el parametro D0 debe ser finito")
    if D0<=0:
        raise ValueError(f"El parametro D0 ({D0}) debe ser positivo")

    arbolminimo = primm(grafoElevado, base.id)
    tiempos = calcularTiemposMST(arbolminimo, base.id)

    totalCubiertos = set()
    nActualTorres = 0
    torresElegidas = []

    listaCandidatos = obtenerCandidatos(arbolminimo)

    candidatos = {
        id_candidato: obtenerCorredoresVigilados(grafoElevado.obtenerVertice(id_candidato), grafoLaberinto)
        for id_candidato in listaCandidatos
    }

    while nActualTorres < K:
        puntajes = {
            id_candidato: 0
            for id_candidato in listaCandidatos
        }
        for candidato in puntajes:
            Cp = calcularCoberturaActual(candidatos[candidato], totalCubiertos)
            Dr = tiempos[candidato]
            Sp = (Cp)/((1 + Dr)/D0)

            puntajes[candidato] = Sp

        if all(v == 0 for v in puntajes.values()):
            break

        mejor = listaCandidatos[0]
        for candidato in puntajes:
            if candidato == mejor:
                continue
            elif puntajes[candidato] > puntajes[mejor]:
                mejor = candidato
            elif puntajes[candidato] == puntajes[mejor]:
                if tiempos[candidato] < tiempos[mejor]:
                    mejor = candidato
                elif candidato < mejor:
                    mejor = candidato

        pos = obtenerPosicionCandidato(mejor, listaCandidatos)
        listaCandidatos.pop(pos)
        for corredor in candidatos[mejor]:
            totalCubiertos.add(corredor)
        torresElegidas.append(mejor)
        nActualTorres += 1

    return arbolminimo, torresElegidas, totalCubiertos
        

def obtenerPosicionCandidato(candidato: int, listacandidatos: list[int]):
    pos = 0
    for i in range(0, len(listacandidatos)):
        if listacandidatos[i] == candidato:
            return i
    raise ValueError(f"El candidato {candidato} no se encuentra dentro de la lista de candidatos")

def calcularCoberturaActual(corredoresVigilados: list[Arco_laberinto], totalcubiertos:set):
    suma = 0
    for corredor in corredoresVigilados:
        if corredor not in totalcubiertos:
            suma = suma + corredor.longitud
    return suma

def obtenerCandidatos(arbol: list[Arco_elevado]):
    candidatos = []
    if len(arbol) == 0:
        return []
    for arco in arbol:
        v1 = arco.vertices[0]
        v2 = arco.vertices[1]
        if v1.tipo == TipoVertice.CANDIDATO_TORRE and v1.id not in candidatos:
            candidatos.append(v1.id)
        if v2.tipo == TipoVertice.CANDIDATO_TORRE and v2.id not in candidatos:
            candidatos.append(v2.id)
    return candidatos