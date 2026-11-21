from src.structures.Vertice import Vertice, TipoVertice
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Arco_laberinto import Arco_laberinto
from src.structures.Puente import Puente

"""
Builds the scenario objects from the validated JSON data.

Converts vertex definitions into Vertice instances and creates the
corresponding graph edges using references to their actual vertices.
Returns the vertices and edges for both the elevated and labyrinth graphs.
"""

def construirObjetosEscenario(datos: dict):
    verticesElevado = []
    arcosElevado = []
    alturasTorres = {}

    verticesLaberinto = []
    arcosLaberinto = []

    for vertice in datos["grafoElevado"]["vertices"]:
        tipo = TipoVertice(vertice["tipo"])
        if tipo == TipoVertice.CANDIDATO_TORRE:
            verticesElevado.append(Vertice(vertice["id"], vertice["x"], vertice["y"], tipo, vertice["radioVigilancia"]))
            alturasTorres[vertice["id"]] = vertice["alturaTorre"]
        else:
            verticesElevado.append(Vertice(vertice["id"], vertice["x"], vertice["y"], tipo))
    verticesElevadoPorId = {vertice.id: vertice for vertice in verticesElevado}
    for arco in datos["grafoElevado"]["arcos"]:
        if arco["tipo"] == "camino":
            arcosElevado.append(Arco_elevado(verticesElevadoPorId[arco["origen"]], verticesElevadoPorId[arco["destino"]], arco["tPie"], arco["tMoto"]))
        elif arco["tipo"] == "puente":
            arcosElevado.append(Puente(verticesElevadoPorId[arco["origen"]], verticesElevadoPorId[arco["destino"]], arco["tPie"], arco["tMoto"], arco["resistenciaMaxima"], arco["resistenciaActual"]))
        else:
            raise ValueError(f"Detectado Arco elevado sin tipo válido: {arco}")


    for vertice in datos["grafoLaberinto"]["vertices"]:
        tipo = TipoVertice(vertice["tipo"])
        verticesLaberinto.append(Vertice(vertice["id"], vertice["x"], vertice["y"], tipo))
    verticesLaberintoPorId = {vertice.id: vertice for vertice in verticesLaberinto}
    for arco in datos["grafoLaberinto"]["arcos"]:
        arcosLaberinto.append(Arco_laberinto(verticesLaberintoPorId[arco["origen"]], verticesLaberintoPorId[arco["destino"]], arco["longitud"], arco["velocidad"]))

    return verticesElevado, arcosElevado, verticesLaberinto, arcosLaberinto, alturasTorres