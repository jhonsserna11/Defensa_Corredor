
import pytest

from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_elevado import Arco_elevado


@pytest.fixture
def vertices():
    a = Vertice(1, 10, 10, TipoVertice.TRANSITO)
    b = Vertice(2, 20, 20, TipoVertice.TRANSITO)
    return a, b


@pytest.mark.parametrize("tiempo", [10, 10.5])
def test_tiempo_valido(vertices, tiempo):
    a, b = vertices

    arco = Arco_elevado(a, b, tiempo, tiempo)

    assert arco.tPie == tiempo
    assert arco.tMoto == tiempo


def test_tiempos_none_permitidos(vertices):
    a, b = vertices

    arco = Arco_elevado(a, b, None, None)

    assert arco.tPie is None
    assert arco.tMoto is None


@pytest.mark.parametrize("tiempo", [0, -1, -10.5])
def test_tiempo_no_positivo(vertices, tiempo):
    a, b = vertices

    with pytest.raises(ValueError):
        Arco_elevado(a, b, tiempo, 5)


@pytest.mark.parametrize("tiempo", [float("inf"), float("-inf"), float("nan")])
def test_tiempo_no_finito(vertices, tiempo):
    a, b = vertices

    with pytest.raises(ValueError):
        Arco_elevado(a, b, tiempo, 5)


@pytest.mark.parametrize("tiempo", ["10", True, False, [], {}])
def test_tipo_tiempo_invalido(vertices, tiempo):
    a, b = vertices

    with pytest.raises(TypeError):
        Arco_elevado(a, b, tiempo, 5)


def test_un_medio_permitido_y_otro_no(vertices):
    a, b = vertices

    arco = Arco_elevado(a, b, 10, None)

    assert arco.tPie == 10
    assert arco.tMoto is None

    arco = Arco_elevado(a, b, None, 15)

    assert arco.tPie is None
    assert arco.tMoto == 15
