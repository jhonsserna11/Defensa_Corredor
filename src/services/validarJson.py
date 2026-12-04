from src.structures.Vertice import TipoVertice
import math

"""Validates scenario JSON data and ensures its structure and values meet the required constraints."""
def validarJson(json: dict) -> bool:
    if "version" not in json:
        raise ValueError("El JSON debe tener el parametro version")
    if not isinstance(json["version"], int) or isinstance(json["version"], bool) or json["version"]<=0:
        raise ValueError("El parametro version debe tener valor entero positivo")

    if "nombre" not in json:
        raise ValueError("El JSON debe tener el parametro nombre")
    if not isinstance(json["nombre"], str):
        raise ValueError("El parametro nombre debe ser tipo string")
    if not json["nombre"].strip():
        raise ValueError("El parametro nombre no puede estar vacio ni contener unicamente espacios")
    if len(json["nombre"]) == 0:
        raise ValueError("El parametro nombre no puede ser vacio")

    if "config" not in json:
        raise ValueError("El JSON debe tener el parametro config")
    if not isinstance(json["config"], dict):
        raise ValueError("El parametro config debe ser un diccionario")
    
    if "beta" not in json["config"]:
        raise ValueError("Debe existir el parametro beta dentro de combate")
    if not isinstance(json["config"]["beta"], (float, int)) or isinstance(json["config"]["beta"], bool):
            raise ValueError("el parametro beta debe ser numerico")
    if not math.isfinite(json["config"]["beta"]):
        raise ValueError("El parametro beta debe ser finito")
    if json["config"]["beta"]<0:
            raise ValueError("El parametro beta debe ser mayor o igual a cero")
    
    if "alpha" not in json["config"]:
        raise ValueError("Debe existir el parametro alpha dentro de combate")
    if not isinstance(json["config"]["alpha"], (float, int)) or isinstance(json["config"]["alpha"], bool):
        raise ValueError("el parametro alpha debe ser numerico")
    if not math.isfinite(json["config"]["alpha"]):
        raise ValueError("El parametro alpha debe ser finito")
    if json["config"]["alpha"]<0:
        raise ValueError("El parametro alpha debe ser mayor o igual a cero")

    
    if "K" not in json["config"]:
        raise ValueError("Debe existir el parametro K dentro de planificacion")
    if not isinstance(json["config"]["K"], int) or isinstance(json["config"]["K"], bool) or json["config"]["K"] <= 0:
        raise ValueError("El parametro K debe ser entero positivo")

    if "D0" not in json["config"]:
        raise ValueError("Debe existir el parametro D0 dentro de planificacion")
    if not isinstance(json["config"]["D0"], (float, int)) or isinstance(json["config"]["D0"], bool) or json["config"]["D0"] <= 0:
         raise ValueError("El parametro D0 debe ser numerico positivo")
    if not math.isfinite(json["config"]["D0"]):
        raise ValueError("El parametro D0 debe ser finito")

    if "puenteTiempoReconstruccion" not in json["config"]:
         raise ValueError("El parametro puenteTiempoReconstruccion debe existir en config")
    if not isinstance(json["config"]["puenteTiempoReconstruccion"], (float, int)) or isinstance(json["config"]["puenteTiempoReconstruccion"], bool):
         raise ValueError("El parametro puenteTiempoReconstruccion debe ser numerico")
    if not math.isfinite(json["config"]["puenteTiempoReconstruccion"]):
        raise ValueError("El parametro puenteTiempoReconstruccion debe ser finito")
    if json["config"]["puenteTiempoReconstruccion"]<=0:
        raise ValueError("el parametro puenteTiempoReconstruccion debe ser postivo")

    if "puentePersonalRequerido" not in json["config"]:
        raise ValueError("El parametro puenteTiempoReconstruccion debe existir en config")
    if not isinstance(json["config"]["puentePersonalRequerido"], int) or isinstance(json["config"]["puentePersonalRequerido"], bool):
         raise ValueError("EL parametro puentePersonalRequerido debe ser entero")
    if json["config"]["puentePersonalRequerido"] <= 0:
         raise ValueError("El parametro puentePersonalRequerido debe ser positivo")

    if "presupuestoInicial" not in json:
         raise ValueError("El parametro presupuestoInicial debe existir en el json")
    if not isinstance(json["presupuestoInicial"], (float, int)) or isinstance(json["presupuestoInicial"], bool):
         raise ValueError("El parametro presupuestoInicial debe ser numerico")
    if not math.isfinite(json["presupuestoInicial"]):
        raise ValueError("El parametro presupuestoInicial debe ser finito")
    if json["presupuestoInicial"] < 0:
         raise ValueError("El parametro presupuestoInicial debe ser positivo")

    if "grafoElevado" not in json:
        raise ValueError("El parametro grafoElevado debe existir en el json")
    if not isinstance(json["grafoElevado"], dict):
        raise ValueError("El parametro grafoElevado debe ser tipo diccionario")
    
    if "vertices" not in json["grafoElevado"]:
        raise ValueError("El parametro vertices debe existir en grafoElevado")
    if not isinstance(json["grafoElevado"]["vertices"], list):
        raise ValueError("EL parametro vertices de grafoElevado debe ser una lista")
    ids_helipuertos = set()
    for vertice in json["grafoElevado"]["vertices"]:
        if not isinstance(vertice, dict):
            raise ValueError("El contenido de la lista vertices de grafoElevado deben ser diccionarios")
        if "id" not in vertice:
            raise ValueError("Todos los vertices del grafo elevado deben tener id")
        if "x" not in vertice:
            raise ValueError(f"El vertice elevado {vertice["id"]} debe tener el parametro x (coordenada en x)")
        if "y" not in vertice:
            raise ValueError(f"El vertice elevado {vertice["id"]} debe tener el parametro y (coordenada en y)")
        if "tipo" not in vertice:
            raise ValueError(f"El vertice elevado {vertice["id"]} debe tener el parametro tipo")
        if vertice["tipo"] not in [tipo.value for tipo in TipoVertice]:
            raise ValueError(f"El parametro tipo del vertice elevado {vertice["id"]} debe ser un tipo válido")
        if vertice["tipo"] == TipoVertice.HELIPUERTO.value:
            ids_helipuertos.add(vertice["id"])
        if vertice["tipo"] == TipoVertice.CANDIDATO_TORRE.value:
            if "radioVigilancia" not in vertice:
                raise ValueError("El vertice tipo candidato_torre debe tener el parametro radioVigilancia")
            if not isinstance(vertice["radioVigilancia"], (float, int)) or isinstance(vertice["radioVigilancia"], bool) or vertice["radioVigilancia"]<=0:
                raise ValueError(f"El parametro radioVigilancia del vertice elevado {vertice["id"]} debe ser numerico positivo")

            if "alturaTorre" not in vertice:
                raise ValueError("El vertice tipo candidato_torre debe tener el parametro alturaTorre")
            if not isinstance(vertice["alturaTorre"], (float, int)) or isinstance(vertice["alturaTorre"], bool) or vertice["alturaTorre"]<0:
                raise ValueError(f"El parametro alturaTorre del vertice elevado {vertice["id"]} debe ser numerico positivo")

    if "arcos" not in json["grafoElevado"]:
        raise ValueError("El parametro arcos debe existir en grafoElevado")
    if not isinstance(json["grafoElevado"]["arcos"], list):
        raise ValueError("El parametro arcos de grafoElevado debe ser una lista")
    for arco in json["grafoElevado"]["arcos"]:
        if not isinstance(arco, dict):
            raise ValueError("El contenido de la lista arcos de grafoElevado deben ser diccionarios")
        if "tipo" not in arco:
            raise ValueError("Todos los arcos del grafoElevado deben tener el parametro tipo")
        if arco["tipo"] != "camino" and arco["tipo"] != "puente":
            raise ValueError("Los arcos elevados solo pueden ser tipo camino o puente")
        if arco["tipo"] == "puente":
            if "resistenciaMaxima" not in arco:
                raise ValueError("El parametro resistenciaMaxima debe existir en los arcos tipo puente")
            if not isinstance(arco["resistenciaMaxima"], int) or isinstance(arco["resistenciaMaxima"], bool) or arco["resistenciaMaxima"]<=0:
                raise ValueError("El parametro resistenciaMaxima debe ser entero positivo")

            if "resistenciaActual" not in arco:
                raise ValueError("El parametro resistenciaActual debe existir en los arcos tipo puente")
            if not isinstance(arco["resistenciaActual"], int) or isinstance(arco["resistenciaActual"], bool) or arco["resistenciaActual"]<0:
                raise ValueError("El parametro resistenciaActual debe ser entero mayor o igual a cero")

            if arco["resistenciaActual"] > arco["resistenciaMaxima"]:
                raise ValueError("El parametro resistenciaActual debe ser menor o igual que la resistenciaMaxima")
        
        if "origen" not in arco:
            raise ValueError("Todos los arcos del grafoElevado deben tener el parametro origen")

        if "destino" not in arco:
            raise ValueError("Todos los arcos del grafoElevado deben tener el parametro destino")

        if "tPie" not in arco:
            raise ValueError("Todos los arcos del grafoElevado deben tener el parametro tPie")
        if arco["tPie"] is not None:
            if not isinstance(arco["tPie"], (float, int)) or isinstance(arco["tPie"], bool) or arco["tPie"]<=0:
                raise ValueError("El parametro tPie debe ser numerico positivo")

        if "tMoto" not in arco:
            raise ValueError("Todos los arcos del grafoElevado deben tener el parametro tMoto")
        if arco["tMoto"] is not None:    
            if not isinstance(arco["tMoto"], (float, int)) or isinstance(arco["tMoto"], bool) or arco["tMoto"]<=0:
                raise ValueError("El parametro tMoto debe ser numerico positivo")

        if arco["tPie"] is None and arco["tMoto"] is None:
            raise ValueError("Ningun arco elevado puede tener tPie y tMoto como null al mismo tiempo")


    if "grafoLaberinto" not in json:
        raise ValueError("El parametro grafoLaberinto debe existir en el json")
    if not isinstance(json["grafoLaberinto"], dict):
        raise ValueError("El parametro grafoLaberinto debe ser tipo diccionario")

    if "vertices" not in json["grafoLaberinto"]:
        raise ValueError("El parametro vertices debe existir en grafoLaberinto")
    if not isinstance(json["grafoLaberinto"]["vertices"], list):
        raise ValueError("El parametro vertices de grafoLaberinto debe ser tipo lista")
    for vertice in json["grafoLaberinto"]["vertices"]:
        if not isinstance(vertice, dict):
            raise ValueError("El contenido de la lista vertices de grafoLaberinto deben ser diccionarios")
        if "id" not in vertice:
            raise ValueError("El parametro id debe existir en todos los vertices de grafoLaberinto")
        if "x" not in vertice:
            raise ValueError(f"El vertice laberinto {vertice["id"]} debe tener el parametro x (coordenada en x)")
        if "y" not in vertice:
            raise ValueError(f"El vertice laberinto {vertice["id"]} debe tener el parametro y (coordenada en y)")
        if "tipo" not in vertice:
            raise ValueError(f"El vertice laberinto {vertice["id"]} debe tener el parametro tipo")
        if vertice["tipo"] not in [tipo.value for tipo in TipoVertice]:
            raise ValueError(f"El parametro tipo del vertice laberinto {vertice["id"]} debe ser un tipo válido")

    if "arcos" not in json["grafoLaberinto"]:
        raise ValueError("El parametro arcos debe existir en grafoLaberinto")
    if not isinstance(json["grafoLaberinto"]["arcos"], list):
        raise ValueError("El parametro arcos de grafoLaberinto debe ser tipo lista")
    for arco in json["grafoLaberinto"]["arcos"]:
        if not isinstance(arco, dict):
            raise ValueError("El contenido de la lista arcos de grafoLaberinto deben ser diccionarios")
        if "origen" not in arco:
            raise ValueError("El parametro origen debe existir en todos los arcos laberinto")
        if "destino" not in arco:
            raise ValueError("El parametro destino debe existir en todos los arcos laberinto")
        if "longitud" not in arco:
            raise ValueError("El parametro longitud debe existir en todos los arcos laberinto")
        if not isinstance(arco["longitud"], (float, int)) or isinstance(arco["longitud"], bool) or arco["longitud"]<=0:
            raise ValueError("El parametro longitud debe ser numerico positivo para todos los arcos laberinto")
        if "velocidad" not in arco:
            raise ValueError("El parametro velocidad debe existir en todos los arcos laberinto")
        if not isinstance(arco["velocidad"], (float, int)) or isinstance(arco["velocidad"], bool) or arco["velocidad"]<=0:
            raise ValueError("El parametro velocidad debe ser numerico positivo para todos los arcos laberinto")


    if "unidadesEnemigas" not in json:
        raise ValueError("El parametro unidadesEnemigas debe existir en el json")
    if not isinstance(json["unidadesEnemigas"], dict):
        raise ValueError("El parametro unidadesEnemigas debe ser tipo diccionario")

    if "tanques" not in json["unidadesEnemigas"]:
        raise ValueError("El parametro tanques debe existir en unidadesEnemigas")
    if not isinstance(json["unidadesEnemigas"]["tanques"], int) or isinstance(json["unidadesEnemigas"]["tanques"], bool) or json["unidadesEnemigas"]["tanques"]<0:
        raise ValueError("El parametro tanques debe ser entero positivo")

    if "camiones" not in json["unidadesEnemigas"]:
        raise ValueError("El parametro camiones debe existir en unidadesEnemigas")
    if not isinstance(json["unidadesEnemigas"]["camiones"], int) or isinstance(json["unidadesEnemigas"]["camiones"], bool) or json["unidadesEnemigas"]["camiones"]<0:
        raise ValueError("El parametro camiones debe ser entero positivo")

    if "soldadosRobot" not in json["unidadesEnemigas"]:
        raise ValueError("El parametro soldadosRobot debe existir en unidadesEnemigas")
    if not isinstance(json["unidadesEnemigas"]["soldadosRobot"], int) or isinstance(json["unidadesEnemigas"]["soldadosRobot"], bool) or json["unidadesEnemigas"]["soldadosRobot"]<0:
        raise ValueError("El parametro soldadosRobot debe ser entero positivo")


    if "helicopteros" not in json:
        raise ValueError("El parametro helicopteros debe existir en el json")
    if not isinstance(json["helicopteros"], list):
        raise ValueError("El parametro helicopteros debe ser tipo lista")
    ids_helicopteros = set()
    for helicoptero in json["helicopteros"]:
        if not isinstance(helicoptero, dict):
            raise ValueError("Los parametros dentro de la lista helicopteros deben ser diccionarios")
        if "id" not in helicoptero:
            raise ValueError("El parametro id debe existir en todos los helicopteros")
        if helicoptero["id"] in ids_helicopteros:
            raise ValueError(f"El id {helicoptero['id']} esta repetido en la lista de helicopteros")
        ids_helicopteros.add(helicoptero["id"])
        if "posicionInicial" not in helicoptero:
            raise ValueError(f"El parametro posicionIncial debe existir en el helicoptero {helicoptero["id"]}")
        if not isinstance(helicoptero["posicionInicial"], int) or isinstance(helicoptero["posicionInicial"], bool):
            raise ValueError(f"La posicionInicial del helicoptero {helicoptero['id']} debe ser un entero")
        if helicoptero["posicionInicial"] not in ids_helipuertos:
            raise ValueError(f"La posicionInicial del helicoptero {helicoptero['id']} debe corresponder a un vertice HELIPUERTO existente")
        if "velocidad" not in helicoptero:
            raise ValueError(f"El parametro velocidad debe existir en el helicoptero {helicoptero["id"]}")
        if not isinstance(helicoptero["velocidad"], (float, int)) or isinstance(helicoptero["velocidad"], bool) or helicoptero["velocidad"]<=0:
            raise ValueError(f"El parametro velocidad del helicoptero {helicoptero["id"]} debe ser numerico y positivo")

        if "costo" not in helicoptero:
            raise ValueError(f"El parametro costo debe existir en el helicoptero {helicoptero["id"]}")
        if not isinstance(helicoptero["costo"], (float, int)) or isinstance(helicoptero["costo"], bool) or helicoptero["costo"]<=0:
            raise ValueError(f"El parametro costo del helicoptero {helicoptero["id"]} debe ser numerico y positivo")

        if "usosMaximos" not in helicoptero:
            raise ValueError(f"El parametro usosMaximos debe existir en el helicoptero {helicoptero["id"]}")
        if not isinstance(helicoptero["usosMaximos"], int) or isinstance(helicoptero["usosMaximos"], bool) or helicoptero["usosMaximos"]<=0:
            raise ValueError(f"El parametro usosMaximos del helicoptero {helicoptero["id"]} debe ser numerico positivo")
    
    return True