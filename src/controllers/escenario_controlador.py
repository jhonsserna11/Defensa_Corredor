
import json

from src.services.validarJson import validarJson
from src.services.construirGrafos import construirGrafos


class ScenarioController:

    def cargarEscenario(self, rutaArchivo):
        # 1. Leer el archivo
        with open(rutaArchivo, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        # 2. Validar su contenido
        validarJson(datos)

        # 3. Construir las estructuras
        grafos = construirGrafos(datos)

        # 4. Retornar el resultado
        return {
            "datos": datos,
            "grafos": grafos
        }
