import pygame

from src.structures.Vertice import TipoVertice
"""
    Handles the graphical representation of a minimum spanning tree.
    """
class RenderizarArbolMinimo:
    FONDO_PANEL = (34, 39, 50)
    COLOR_ARCO = (245, 190, 60)
    COLOR_VERTICE = (83, 111, 145)
    BLANCO = (235, 235, 235)

    COLORES_VERTICES = {
        TipoVertice.BASE: (245, 190, 60),
        TipoVertice.CANDIDATO_TORRE: (65, 145, 220),
        TipoVertice.TRANSITO: (160, 165, 175),
        TipoVertice.HELIPUERTO: (175, 100, 220),
        TipoVertice.ENTRADA: (65, 190, 130),
        TipoVertice.SALIDA: (220, 75, 75)
    }

    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.fuente = pygame.font.SysFont("Arial", 14, bold=True)
        self.fuente_pesos = pygame.font.SysFont("Arial", 13, bold=True)

    def dibujar(self, arbol_minimo, grafo_elevado, area):
        pygame.draw.rect(
            self.pantalla,
            self.FONDO_PANEL,
            area,
            border_radius=10
        )

        vertices = set()

        for arco in arbol_minimo:
            v1 = arco.vertices[0]
            v2 = arco.vertices[1]

            if v1.id not in vertices:
                vertices.add(v1.id)
            if v2.id not in vertices:
                vertices.add(v2.id)

        vertices = [
            grafo_elevado.obtenerVertice(id_vertice)
            for id_vertice in vertices
        ]

        if not vertices:
            return

        min_x = min(vertice.posX for vertice in vertices)
        max_x = max(vertice.posX for vertice in vertices)

        min_y = min(vertice.posY for vertice in vertices)
        max_y = max(vertice.posY for vertice in vertices)

        margen = 45

        ancho_disponible = area.width - margen * 2
        alto_disponible = area.height - margen * 2

        ancho_arbol = max_x - min_x
        alto_arbol = max_y - min_y

        escala_x = (
            ancho_disponible / ancho_arbol
            if ancho_arbol > 0
            else float("inf")
        )

        escala_y = (
            alto_disponible / alto_arbol
            if alto_arbol > 0
            else float("inf")
        )

        escala = (
            min(escala_x, escala_y)
            if ancho_arbol > 0 or alto_arbol > 0
            else 1
        )

        ancho_escalado = ancho_arbol * escala
        alto_escalado = alto_arbol * escala

        desplazamiento_x = (ancho_disponible - ancho_escalado) / 2
        desplazamiento_y = (alto_disponible - alto_escalado) / 2

        posiciones = {}

        for vertice in vertices:
            x = (
                area.x + margen + desplazamiento_x
                + (vertice.posX - min_x) * escala
            )

            y = (
                area.y + margen + desplazamiento_y
                + (vertice.posY - min_y) * escala
            )

            posiciones[vertice.id] = (round(x), round(y))

        for arco in arbol_minimo:
            v1 = arco.vertices[0]
            v2 = arco.vertices[1]

            pygame.draw.line(
                self.pantalla,
                self.COLOR_ARCO,
                posiciones[v1.id],
                posiciones[v2.id],
                3
            )

            x_m = (posiciones[v1.id][0] + posiciones[v2.id][0]) // 2
            y_m = (posiciones[v1.id][1] + posiciones[v2.id][1]) // 2
            texto_peso = self.fuente_pesos.render(
                str(arco.tPie),
                True,
                self.BLANCO
            )

            rect_peso = texto_peso.get_rect(
                center=(x_m, y_m)
            )

            pygame.draw.rect(
                self.pantalla,
                self.FONDO_PANEL,
                rect_peso.inflate(8, 6),
                border_radius=4
            )

            self.pantalla.blit(texto_peso, rect_peso)
        for vertice in vertices:
            posicion = posiciones[vertice.id]
            color = self.COLORES_VERTICES[vertice.tipo]

            pygame.draw.circle(
                self.pantalla,
                color,
                posicion,
                10
            )
            texto = self.fuente.render(
                str(vertice.id),
                True,
                self.BLANCO
            )

            rect_texto = texto.get_rect(center=posicion)

            self.pantalla.blit(texto, rect_texto)
