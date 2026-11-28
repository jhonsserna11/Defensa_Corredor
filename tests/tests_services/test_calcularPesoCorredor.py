import pytest

from src.services.calcularPesoCorredor import calcularPesoCorredor
from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_laberinto import Arco_laberinto
from src.domain.EstadoBatalla import EstadoBatalla


def test_corredor_sin_torres_ni_soldados():
    # Arrange
    v1 = Vertice(1, 10, 10, TipoVertice.ENTRADA)
    v2 = Vertice(2, 20, 10, TipoVertice.SALIDA)

    corredor = Arco_laberinto(v1, v2, 10, 2)

    estado = EstadoBatalla(
        torres={},
        soldados={},
        convoy=None,
        helicopteros={},
        presupuesto=None,
        alpha=0.5,
        beta=0
    )
    resultado = calcularPesoCorredor(estado, corredor)

    assert resultado == pytest.approx(5.0)

