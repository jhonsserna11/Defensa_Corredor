
import json

from src.services.validarJson import validarJson
from src.services.construirObjetosEscenario import construirObjetosEscenario
from src.services.construirGrafos import construirGrafos


"""
Controls the scenario loading process.

Reads the JSON file, validates its contents, builds the scenario objects,
and constructs both graphs to make them available to the application.
"""

class escenario_controlador:

    def cargarEscenario(self, rutaArchivo):
        # Read the JSON file
        with open(rutaArchivo, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        # Validate its contents
        validarJson(datos)

        # Build the scenario objects
        verticesElevado, arcosElevado, verticesLaberinto, arcosLaberinto = construirObjetosEscenario(datos)

        # Construct both graphs
        grafoElevado, grafoLaberinto = construirGrafos(verticesElevado, arcosElevado, verticesLaberinto, arcosLaberinto)

        # Return the loaded scenario
        return {
            "datos": datos,
            "grafoElevado": grafoElevado,
            "grafoLaberinto": grafoLaberinto
        }

