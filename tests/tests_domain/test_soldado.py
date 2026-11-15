from types import SimpleNamespace

import pytest

from src.domain.Soldado import EspecialidadSoldado, Soldado
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Arco_laberinto import Arco_laberinto
from src.structures.Grafo import Grafo
from src.structures.Vertice import TipoVertice, Vertice


@pytest.fixture
def torre():
    return Vertice(1, 0, 0, TipoVertice.CANDIDATO_TORRE, 1)


def crear_enemigo(id, posX, posY, resisActual):
    return SimpleNamespace(
        id=id,
        posicion=SimpleNamespace(posX=posX, posY=posY),
        resisActual=resisActual,
    )


@pytest.mark.parametrize(
    ("especialidad", "costo", "dano", "alcance", "frecuencia"),
    [
        (EspecialidadSoldado.INFANTERIA, 100, 10, 5, 1),
        (EspecialidadSoldado.FRANCOTIRADOR, 300, 50, 20, 0.5),
        (EspecialidadSoldado.ARTILLERO, 500, 100, 15, 0.2),
    ],
)
def test_estadisticas_por_especialidad(
    especialidad,
    costo,
    dano,
    alcance,
    frecuencia,
):
    soldado = Soldado(especialidad)

    assert soldado.costo == costo
    assert soldado.dano == dano
    assert soldado.alcance_base == alcance
    assert soldado.frecuencia_ataques == frecuencia


def test_rechaza_especialidad_invalida():
    with pytest.raises(TypeError):
        Soldado("infanteria")


@pytest.mark.parametrize(
    ("beta", "altura"),
    [
        (0.5, 4),
        (0, 0),
    ],
)
def test_alcance_efectivo(beta, altura):
    soldado = Soldado(EspecialidadSoldado.FRANCOTIRADOR)

    assert soldado.alcance_efectivo(beta, altura) == 20 * (1 + beta * altura)


@pytest.mark.parametrize(
    ("beta", "altura"),
    [
        (-0.1, 2),
        (0.1, -2),
        (float("inf"), 2),
        (0.1, float("nan")),
    ],
)
def test_rechaza_beta_o_altura_invalida(beta, altura):
    soldado = Soldado(EspecialidadSoldado.INFANTERIA)

    with pytest.raises(ValueError):
        soldado.alcance_efectivo(beta, altura)


def test_ataca_en_la_primera_actualizacion_despues_de_llegar(torre):
    soldado = Soldado(EspecialidadSoldado.INFANTERIA)
    enemigo = crear_enemigo(1, 1, 0, 30)

    assert soldado.actualizar_combate([enemigo], torre, 0, 0, 0) is None

    soldado.llegar_a_torre()
    resultado = soldado.actualizar_combate([enemigo], torre, 0, 0, 10)

    assert resultado.objetivos == (enemigo,)
    assert enemigo.resisActual == 20


def test_combate_usa_posiciones_de_los_dos_grafos():
    base = Vertice(10, -1, 0, TipoVertice.BASE)
    vertice_torre = Vertice(11, 0, 0, TipoVertice.CANDIDATO_TORRE, 1)
    grafo_elevado = Grafo(
        [base, vertice_torre],
        [Arco_elevado(base, vertice_torre, 1, None)],
        Arco_elevado,
    )

    entrada = Vertice(20, 4, 0, TipoVertice.ENTRADA)
    salida = Vertice(21, 20, 0, TipoVertice.SALIDA)
    grafo_laberinto = Grafo(
        [entrada, salida],
        [Arco_laberinto(entrada, salida, 100, 1)],
        Arco_laberinto,
    )
    enemigo = SimpleNamespace(
        id=1,
        posicion=grafo_laberinto.obtenerVertice(entrada.id),
        resisActual=10,
    )

    soldado = Soldado(EspecialidadSoldado.INFANTERIA)
    soldado.llegar_a_torre()
    resultado = soldado.actualizar_combate(
        [enemigo],
        grafo_elevado.obtenerVertice(vertice_torre.id),
        altura_torre=0,
        beta=0,
        instante=0,
    )

    assert resultado.objetivos == (enemigo,)
    assert resultado.recompensas_generadas == 1


@pytest.mark.parametrize(
    ("especialidad", "dano"),
    [
        (EspecialidadSoldado.INFANTERIA, 10),
        (EspecialidadSoldado.FRANCOTIRADOR, 50),
    ],
)
def test_infante_y_francotirador_eligen_menor_resistencia_y_desempatan_por_id(
    torre,
    especialidad,
    dano,
):
    soldado = Soldado(especialidad)
    soldado.llegar_a_torre()
    enemigos = [
        crear_enemigo(8, 1, 0, 80),
        crear_enemigo(7, 2, 0, 50),
        crear_enemigo(2, 3, 0, 50),
    ]

    resultado = soldado.actualizar_combate(enemigos, torre, 0, 0, 0)

    assert resultado.objetivos == (enemigos[2],)
    if dano == 50:
        assert resultado.eliminados == (enemigos[2],)
        assert resultado.recompensas_generadas == 1
    else:
        assert resultado.eliminados == ()
        assert enemigos[2].resisActual == 50 - dano


def test_artillero_ataca_a_todos_los_enemigos_en_rango_y_no_duplica_recompensas(
    torre,
):
    soldado = Soldado(EspecialidadSoldado.ARTILLERO)
    soldado.llegar_a_torre()
    enemigos = [
        crear_enemigo(5, 10, 0, 100),
        crear_enemigo(1, 0, 15, 80),
        crear_enemigo(3, 15.1, 0, 100),
    ]

    resultado = soldado.actualizar_combate(enemigos, torre, 0, 0, 0)

    assert {enemigo.id for enemigo in resultado.objetivos} == {1, 5}
    assert {enemigo.id for enemigo in resultado.eliminados} == {1, 5}
    assert resultado.recompensas_generadas == 2
    assert enemigos[2].resisActual == 100
    assert soldado.actualizar_combate(enemigos, torre, 0, 0, 5) is None


@pytest.mark.parametrize(
    ("especialidad", "intervalo"),
    [
        (EspecialidadSoldado.INFANTERIA, 1),
        (EspecialidadSoldado.FRANCOTIRADOR, 2),
        (EspecialidadSoldado.ARTILLERO, 5),
    ],
)
def test_respeta_intervalo_de_ataque(torre, especialidad, intervalo):
    soldado = Soldado(especialidad)
    soldado.llegar_a_torre()
    enemigo = crear_enemigo(1, 0, 0, 10000)

    assert soldado.actualizar_combate([enemigo], torre, 0, 0, 0) is not None
    assert (
        soldado.actualizar_combate(
            [enemigo],
            torre,
            0,
            0,
            intervalo - 0.01,
        )
        is None
    )
    assert (
        soldado.actualizar_combate(
            [enemigo],
            torre,
            0,
            0,
            intervalo,
        )
        is not None
    )


def test_alcance_efectivo_se_usa_para_filtrar_objetivos(torre):
    soldado = Soldado(EspecialidadSoldado.INFANTERIA)
    soldado.llegar_a_torre()
    enemigo_en_rango = crear_enemigo(1, 7.5, 0, 30)
    enemigo_fuera_de_rango = crear_enemigo(2, 7.51, 0, 30)

    resultado = soldado.actualizar_combate(
        [enemigo_en_rango, enemigo_fuera_de_rango],
        torre,
        altura_torre=1,
        beta=0.5,
        instante=0,
    )

    assert resultado.objetivos == (enemigo_en_rango,)
    assert enemigo_fuera_de_rango.resisActual == 30


def test_rechaza_ids_de_enemigos_duplicados(torre):
    soldado = Soldado(EspecialidadSoldado.ARTILLERO)
    soldado.llegar_a_torre()
    enemigos = [
        crear_enemigo(1, 1, 0, 100),
        crear_enemigo(1, 2, 0, 100),
    ]

    with pytest.raises(ValueError):
        soldado.actualizar_combate(enemigos, torre, 0, 0, 0)
