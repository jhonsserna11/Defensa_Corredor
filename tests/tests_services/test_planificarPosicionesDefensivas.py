from src.services.planificarPosicionesDefensivas import planificarPosicionesDefensivas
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

