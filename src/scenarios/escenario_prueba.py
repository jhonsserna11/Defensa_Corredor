
from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Arco_laberinto import Arco_laberinto
from src.structures.Puente import Puente

from src.services.construirGrafos import construirGrafos


def crear_escenario_prueba():

    # ==========================================
    # GRAFO ELEVADO (GE)
    # ==========================================

    verticesElevado = [

        Vertice(1, 50, 250, TipoVertice.BASE),

        Vertice(2, 180, 130, TipoVertice.TRANSITO),

        Vertice(
            3, 350, 100,
            TipoVertice.CANDIDATO_TORRE,
            100
        ),

        Vertice(4, 350, 350, TipoVertice.TRANSITO),

        Vertice(
            5, 550, 250,
            TipoVertice.CANDIDATO_TORRE,
            120
        ),

        Vertice(6, 700, 100, TipoVertice.HELIPUERTO)
    ]

    v = {vertice.id: vertice for vertice in verticesElevado}

    arcosElevado = [

        Arco_elevado(v[1], v[2], 5, 3),

        Arco_elevado(v[1], v[3], 4, 2),

        Puente(
            v[2],
            v[4],
            6,
            4,
            3,
            1
        ),

        Arco_elevado(v[4], v[5], 4, 2),

        Arco_elevado(v[3], v[5], 8, 5),

        Arco_elevado(v[5], v[6], 3, 2)
    ]

    # ==========================================
    # GRAFO DEL LABERINTO (GM)
    # ==========================================

    verticesLaberinto = [

        Vertice(1, 50, 250, TipoVertice.ENTRADA),

        Vertice(2, 200, 100, TipoVertice.TRANSITO),

        Vertice(3, 200, 400, TipoVertice.TRANSITO),

        Vertice(4, 400, 100, TipoVertice.TRANSITO),

        Vertice(5, 400, 400, TipoVertice.TRANSITO),

        Vertice(6, 650, 250, TipoVertice.SALIDA)
    ]

    v = {vertice.id: vertice for vertice in verticesLaberinto}

    arcosLaberinto = [

        Arco_laberinto(v[1], v[2], 100, 10),

        Arco_laberinto(v[1], v[3], 130, 10),

        Arco_laberinto(v[2], v[4], 100, 20),

        Arco_laberinto(v[3], v[5], 100, 10),

        Arco_laberinto(v[4], v[6], 100, 10),

        Arco_laberinto(v[5], v[6], 100, 20),

        Arco_laberinto(v[2], v[5], 180, 15)
    ]

    # ==========================================
    # CONSTRUCCIÓN Y VALIDACIÓN
    # ==========================================

    return construirGrafos(
        verticesElevado,
        arcosElevado,
        verticesLaberinto,
        arcosLaberinto
    )
