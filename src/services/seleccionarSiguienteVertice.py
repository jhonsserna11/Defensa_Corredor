from src.domain.EstadoBatalla import EstadoBatalla
from src.structures.Grafo import Grafo
from src.structures.Vertice import Vertice

from src.algorithms.dijkstra import dijkstra
from src.services.calcularPesoCorredor import calcularPesoCorredor

"""Selects the convoy's next vertex using dynamic route costs and immediate reversal avoidance."""

def seleccionarSiguienteVertice(
    estadoActual: EstadoBatalla,
    grafo: Grafo,
    actual: Vertice,
    anterior: Vertice,
    final: Vertice
):
    ruta, costo = dijkstra(
        estadoActual, grafo, actual, final
    )

    if costo == -1:
        raise ValueError("No existe ruta")
    elif costo == 0:
        return None, []

    if ruta[0] != anterior:
        return ruta[0], ruta

    clave_menor = None
    costo_menor = None
    ruta_menor = None

    for vecino in grafo.obtenerVecinos(actual.id):
        if anterior is not None and vecino == anterior:
            continue

        peso = calcularPesoCorredor(
            estadoActual,
            grafo.obtenerArco(actual.id, vecino.id)
        )

        nueva_ruta, nuevo_costo = dijkstra(
            estadoActual,
            grafo,
            vecino,
            final,
            {actual.id}
        )

        if nuevo_costo == -1:
            continue

        nuevo_costo += peso

        if costo_menor is None or nuevo_costo < costo_menor:
            costo_menor = nuevo_costo
            clave_menor = vecino.id
            ruta_menor = [vecino] + nueva_ruta

    if clave_menor is None:
        return ruta[0], ruta

    return grafo.obtenerVertice(clave_menor), ruta_menor
