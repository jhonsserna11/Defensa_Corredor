
import json

from src.services.validarJson import validarJson
from src.services.construirObjetosEscenario import construirObjetosEscenario
from src.services.construirGrafos import construirGrafos

from src.structures.Vertice import TipoVertice
from src.domain.Escenario import Escenario


"""
Controls the scenario loading process.

Reads and validates a JSON file, builds the scenario objects
and graphs, and creates an Escenario instance.
"""

class escenario_controlador:

    def cargarEscenario(self, rutaArchivo):
        # Read the JSON file
        with open(rutaArchivo, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        # Validate its contents
        validarJson(datos)

        # Build the scenario objects
        verticesElevado, arcosElevado, verticesLaberinto, arcosLaberinto, alturasTorres = construirObjetosEscenario(datos)

        # Construct both graphs
        grafoElevado, grafoLaberinto = construirGrafos(verticesElevado, arcosElevado, verticesLaberinto, arcosLaberinto)

        idBase = idEntrada = idSalida = None

        for vertice in verticesElevado:
            if vertice.tipo == TipoVertice.BASE:
                idBase = vertice.id

        for vertice in verticesLaberinto:
            if vertice.tipo == TipoVertice.ENTRADA:
                idEntrada = vertice.id
            elif vertice.tipo == TipoVertice.SALIDA:
                idSalida = vertice.id

        escenario = Escenario(datos["nombre"], grafoElevado, grafoLaberinto, datos["config"], idBase, idEntrada, idSalida, datos["presupuestoInicial"], datos["unidadesEnemigas"], datos["helicopteros"], alturasTorres)

        # Return the loaded scenario
        return escenario

