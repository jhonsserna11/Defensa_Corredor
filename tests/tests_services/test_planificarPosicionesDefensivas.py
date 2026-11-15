from src.services.planificarPosicionesDefensivas import planificarPosicionesDefensivas
from src.services.construirGrafos import construirGrafos

from src.structures.Grafo import Grafo
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Arco_laberinto import Arco_laberinto
from src.structures.Vertice import Vertice, TipoVertice

def test_seleccionarUnicoCandidato():
    v1elevado= Vertice(1, 0, 0, TipoVertice.BASE)
    v2elevado = Vertice(2, 5, 0, TipoVertice.CANDIDATO_TORRE, 2)
    arcoelevado = Arco_elevado(v1elevado, v2elevado, 5, None)
    grafoElevado = Grafo([v1elevado, v2elevado], [arcoelevado], Arco_elevado)

    v1laberinto = Vertice(1, 4, 0, TipoVertice.ENTRADA)
    v2laberinto = Vertice(2, 6, 0, TipoVertice.SALIDA)
    arcolaberinto = Arco_laberinto(v1laberinto, v2laberinto, 10, 10)
    grafolaberinto = Grafo([v1laberinto, v2laberinto], [arcolaberinto], Arco_laberinto)

    K = 1
    D0 = 1
    arbol, torres, cubiertos = planificarPosicionesDefensivas(grafoElevado, grafolaberinto, v1elevado, K, D0)

    assert len(arbol) == 1
    assert arbol[0] is arcoelevado

    assert torres == [v2elevado.id]

    assert len(cubiertos) == 1
    assert any(corredor is arcolaberinto for corredor in cubiertos)


def test_seleccionaSoloUnaCandidato():
    base = Vertice(1, 1, 5, TipoVertice.BASE)
    v1 = Vertice(2, 5, 5, TipoVertice.CANDIDATO_TORRE, 3)
    v2 = Vertice(3, 6, 5, TipoVertice.CANDIDATO_TORRE, 3)

    arco1 = Arco_elevado(base, v1, 5, 10)
    arco2 = Arco_elevado(v1, v2, 4, 10)

    entrada = Vertice(1, 2, 5, TipoVertice.ENTRADA)
    salida = Vertice(2, 8, 5, TipoVertice.SALIDA)
    vl1 = Vertice(3, 4, 5, TipoVertice.TRANSITO)
    vl2 = Vertice(4, 6, 5, TipoVertice.TRANSITO)

    x = Arco_laberinto(entrada, vl1, 10, 10)
    y = Arco_laberinto(vl1, vl2, 8, 10)
    z = Arco_laberinto(vl2, salida, 6, 10)

    grafoElevado = Grafo([base, v1, v2], [arco1, arco2], Arco_elevado)
    grafoLaberinto = Grafo([entrada, salida, vl1, vl2], [x, y, z], Arco_laberinto)

    K = 2
    D0 = 1

    arbol, torres, totalcubiertos = planificarPosicionesDefensivas(grafoElevado, grafoLaberinto, base, K, D0)

    assert len(arbol) == 2
    assert arco1 in arbol
    assert arco2 in arbol

    assert torres == [v1.id]

    assert len(totalcubiertos) == 3
    assert any(c is x for c in totalcubiertos)
    assert any(c is y for c in totalcubiertos)
    assert any(c is z for c in totalcubiertos)

    assert sum(c.longitud for c in totalcubiertos) == 24


def test_casoGrafoDe5Vertices():
    base = Vertice(1, 2, 10, TipoVertice.BASE)
    candidato1 = Vertice(2, 0, 0, TipoVertice.CANDIDATO_TORRE, 1.1)
    candidato2 = Vertice(3, 4, 0, TipoVertice.CANDIDATO_TORRE, 1.1)
    candidato3 = Vertice(4, 2, 0, TipoVertice.CANDIDATO_TORRE, 1.1)
    v1 = Vertice(5, 10, 10, TipoVertice.TRANSITO)

    a1 = Arco_elevado(base, candidato1, 1, None)
    a2 = Arco_elevado(base, candidato2, 1, None)
    a3 = Arco_elevado(base, candidato3, 10, None)
    a4 = Arco_elevado(base, v1, 20, None)

    entrada = Vertice(1, -2, 0, TipoVertice.ENTRADA)
    vl1 = Vertice(2, 0, 0, TipoVertice.TRANSITO)
    vl2 = Vertice(3, 2, 0, TipoVertice.TRANSITO)
    vl3 = Vertice(4, 4, 0, TipoVertice.TRANSITO)
    salida = Vertice(5, 6, 0, TipoVertice.SALIDA)

    al1 = Arco_laberinto(entrada, vl1, 10, 1)
    al2 = Arco_laberinto(vl1, vl2, 10, 1)
    al3 = Arco_laberinto(vl2, vl3, 10, 1)
    al4 = Arco_laberinto(vl3, salida, 10, 1)

    grafoElevado, grafoLaberinto = construirGrafos([base, candidato3, candidato2, candidato1, v1], [a1, a2, a3, a4], [entrada, vl1, vl2, vl3, salida], [al1, al2, al3, al4])

    arbol, torres, totalcubiertos = planificarPosicionesDefensivas(grafoElevado, grafoLaberinto, base, 3, 1)

    assert torres == [2, 3]

    assert len(totalcubiertos) == 4
    assert any(c is al1 for c in totalcubiertos)
    assert any(c is al2 for c in totalcubiertos)
    assert any(c is al3 for c in totalcubiertos)
    assert any(c is al4 for c in totalcubiertos)

