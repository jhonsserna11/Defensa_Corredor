from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Grafo import Grafo
from src.structures.Arco_laberinto import Arco_laberinto
from math import sqrt

"""Identifies maze corridors covered by a candidate tower's surveillance radius."""
def obtenerCorredoresVigilados(
    candidata: Vertice,
    laberinto: Grafo
) -> list[Arco_laberinto]:

    if not laberinto.claseArcos == Arco_laberinto:
        raise TypeError(f"El parametro laberinto ({laberinto}) debe ser tipo grafo laberinto")
    if not candidata.tipo == TipoVertice.CANDIDATO_TORRE:
        raise ValueError(f"Candidata {candidata} debe ser tipo TORRE")
    if candidata.radioVigilancia is None:
        raise ValueError(f"candidata {candidata} debe tener radio de vigilancia")

    corredores = laberinto.arcos
    cubiertos = []

    for corredor in corredores:
        posx1 = corredor.vertices[0].posX
        posy1 = corredor.vertices[0].posY

        posx2 = corredor.vertices[1].posX
        posy2 = corredor.vertices[1].posY

        punto_medio = (((posx1 + posx2)/2), ((posy1 + posy2)/2))

        distancia = sqrt(
            ((punto_medio[0] - candidata.posX)**2) + ((punto_medio[1] - candidata.posY)**2)
        )

        if distancia <= candidata.radioVigilancia:
            cubiertos.append(corredor)
    return cubiertos