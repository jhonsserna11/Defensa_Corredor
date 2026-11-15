from src.structures.Grafo import Grafo
from src.structures.Arco_elevado import Arco_elevado
from src.structures.Puente import Puente

def primm(grafo: Grafo, idinicial: int):

    if not grafo.existeVertice(idinicial):
        raise ValueError("El vertice inicial no existe en el grafo")

    arbol = []
    visitados = {idinicial}
    candidatos = []

    vecinos = grafo.conexionesVertice(idinicial)
    for vecino in vecinos:
        esCandidato, arco = arcoEsCandidato(vecino)
        if not esCandidato:
            continue
        candidatos.append(arco)

    while len(candidatos) > 0:
        indice_menor = 0

        # Buscar el arco de menor peso

        for i in range(1, len(candidatos)):
            #tPie
            if candidatos[i][0] < candidatos[indice_menor][0]:
                indice_menor = i
            elif candidatos[i][0] == candidatos[indice_menor][0]:
                # idmin
                if candidatos[i][1] < candidatos[indice_menor][1]:
                    indice_menor = i
                elif candidatos[i][1] == candidatos[indice_menor][1]:
                    #idmax
                    if candidatos[i][2] < candidatos[indice_menor][2]:
                        indice_menor = i

        # Eliminarlo de candidatos
        arcoElegido = candidatos.pop(indice_menor)
        # Obtener sus extremos
        extremo0 = arcoElegido[1]
        extremo1 = arcoElegido[2]

        # Si ambos extremos están visitados:
            # Descartar
        
        if extremo0 in visitados and extremo1 in visitados:
            continue
        if extremo0 not in visitados and extremo1 not in visitados:
            continue

        # Si solamente uno está visitado:
            # Agregar arco al árbol
            # Agregar nuevo vértice a visitados
            # Agregar sus arcos candidatos
        
        if extremo0 in visitados and extremo1 not in visitados:
            nuevo = extremo1
        else:
            nuevo = extremo0

        arbol.append(arcoElegido[3])
        visitados.add(nuevo)

        vecinosnuevos = grafo.conexionesVertice(nuevo)
        for vecino in vecinosnuevos:
            esCandidato, arco = arcoEsCandidato(vecino)
            if not esCandidato:
                continue

            ext0 = arco[1]
            ext1 = arco[2]
            if ext0 == nuevo:
                ext = ext1
            else:
                ext = ext0

            if ext in visitados:
                continue
                
            candidatos.append(arco)
        
    return arbol

def arcoEsCandidato(arco: Arco_elevado):
    if arco.tPie is None:
        return False, None
    if isinstance(arco, Puente):
        if not arco.habilitado:
            return False, None
    extremo0 = arco.vertices[0].id 
    extremo1 = arco.vertices[1].id
    if extremo0 < extremo1:
        idmin = extremo0
        idmax = extremo1
    else:
        idmin = extremo1
        idmax = extremo0
    return True, (arco.tPie, idmin, idmax, arco)