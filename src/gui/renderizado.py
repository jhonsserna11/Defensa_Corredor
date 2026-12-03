
import pygame
from pathlib import Path

from src.structures.Vertice import TipoVertice
from src.structures.Puente import Puente

from src.gui.renderizarArbolMinimo import RenderizarArbolMinimo
from src.gui.renderizadoCompra import RenderizadoCompra
from src.gui.renderizadoConvoy import RenderizadoConvoy
from src.gui.renderizadoSoldados import RenderizadoSoldados
from src.gui.renderizadoCombate import RenderizadoCombate
from src.gui.renderizadoAereo import RenderizadoAereo

"""Coordinates the main battle interface and delegates rendering to specialized components."""
class Renderizado:

    # Colores generales
    FONDO = (24, 27, 35)
    PANEL = (34, 39, 50)
    BLANCO = (235, 235, 235)
    GRIS = (150, 155, 165)

    # Colores de vértices
    COLORES_VERTICES = {
        TipoVertice.BASE: (245, 190, 60),
        TipoVertice.CANDIDATO_TORRE: (65, 145, 220),
        TipoVertice.TRANSITO: (160, 165, 175),
        TipoVertice.HELIPUERTO: (175, 100, 220),
        TipoVertice.ENTRADA: (65, 190, 130),
        TipoVertice.SALIDA: (220, 75, 75)
    }

    COLOR_ARCO_ELEVADO = (105, 139, 174)
    COLOR_ARCO_LABERINTO = (105, 155, 119)
    COLOR_PUENTE = (150, 105, 70)

    RADIO_VERTICE = 12

    # Persistent lower control bar dimensions.
    ALTURA_BARRA_INFERIOR = 100
    MARGEN_BARRA_INFERIOR = 10

    def __init__(self, pantalla, grafoElevado, grafoLaberinto, escenario):
        self.pantalla = pantalla
        self.grafoElevado = grafoElevado
        self.grafoLaberinto = grafoLaberinto
        self.escenario = escenario

        self.fuente = pygame.font.SysFont("Arial", 24, bold=True)
        self.fuente_secundaria = pygame.font.SysFont("Arial", 16)
        self.fuente_pesos = pygame.font.SysFont("Arial", 13)

        self.arbolMinimo = None
        self.torresElegidas = None
        self.corredoresCubiertos = None

        self.estadoBatalla = None

        self.botonCalcularPlanificacion = pygame.Rect(0, 0, 250, 45)
        self.botonIniciarBatalla = pygame.Rect(0, 0, 250, 45)

        self.vista_actual = "2d"

        self.opciones_menu = {
            "2d": pygame.Rect(10, 115, 180, 45),
            "isometrica": pygame.Rect(10, 170, 180, 45),
            "planificacion": pygame.Rect(10, 245, 180, 45),
            "info": pygame.Rect(10, 300, 180, 45),
        }

        self.renderizadorArbol = RenderizarArbolMinimo(pantalla)
        self.renderizadoCompra = RenderizadoCompra(pantalla)
        self.renderizadoConvoy = RenderizadoConvoy(pantalla)
        self.renderizadoSoldados = RenderizadoSoldados(self.pantalla)
        self.renderizadoCombate = RenderizadoCombate(pantalla)
        self.eventosCombatePendientes = []

        self.renderizadoAereo = RenderizadoAereo(self.pantalla, self.fuente, self.fuente_secundaria, self.fuente_pesos, self.BLANCO, self.GRIS)
        self.helicopteroSeleccionado = None
        self.modoTransporteAereo = False

        # Load tower sprite while preserving transparency.
        rutaTorre = (
            Path(__file__).resolve().parent.parent/ "assets"/ "images"/ "torre.png"
        )

        imagenOriginal = pygame.image.load(str(rutaTorre)).convert_alpha()

        ancho, alto = imagenOriginal.get_size()
        factor = 72 / max(ancho, alto)

        nuevoTamano = (
            int(ancho * factor),
            int(alto * factor)
        )

        self.imagenTorre = pygame.transform.smoothscale(
            imagenOriginal,
            nuevoTamano
        )

        self.botones_accion = {}

        self.soldadosSeleccionados = set()
        self.posicionesSoldados = {}
        self.torreSeleccionada = None
        self.posicionesTorres = {}

        self.camposInfo = {}
        self.campoInfoActivo = None
        self.textoCampoInfo = ""
        self.errorInfo = None


    def dibujar(self):

        self.pantalla.fill(self.FONDO)

        ancho, alto = self.pantalla.get_size()

        # Menú lateral
        self._dibujar_menu()

        # Main content uses the space above the persistent lower bar.
        barra_y = alto - self.ALTURA_BARRA_INFERIOR
        area = pygame.Rect(
            220,
            20,
            max(0, ancho - 240),
            max(0, barra_y - 30)
        )

        pygame.draw.rect(
            self.pantalla,
            self.FONDO,
            area
        )

        if self.vista_actual == "2d":
            self._dibujar_vista_2d(area)

        elif self.vista_actual == "isometrica":
            self._dibujar_vista_isometrica(area)

        elif self.vista_actual == "planificacion":
            self._dibujar_planificacion(area)

        elif self.vista_actual == "info":
            self._dibujar_info(area)

        # Persistent lower bar, visible in every view.
        self._dibujar_barra_inferior(ancho, alto)

        self.renderizadoCompra.dibujar()
        
        if self.estadoBatalla is not None:
            self.renderizadoAereo.dibujar(
                self.estadoBatalla.helicopteros
            )

    
    def _dibujar_grafo(self, grafo, tipoGrafo: str, panel, arcos_destacados=None, vertices_destacados=None, color_destacado=(245, 190, 60)):

        vertices = grafo.obtenerVertices()
        arcos = grafo.obtenerArcos()

        ids_arcos_destacados = {
            id(arco) for arco in (arcos_destacados or [])
        }

        ids_vertices_destacados = set(vertices_destacados or [])

        if not vertices:
            return

        area = pygame.Rect(
            panel.x + 30,
            panel.y + 100,
            panel.width - 60,
            panel.height - 130
        )

        posiciones = self._calcular_posiciones(vertices, area)

        for arco in arcos:

            v1 = arco.vertices[0]
            v2 = arco.vertices[1]

            p1 = posiciones[v1.id]
            p2 = posiciones[v2.id]

            es_puente = isinstance(arco, Puente)

            if es_puente and arco.resisActual <= 0:
                color = (15, 15, 18)
            elif id(arco) in ids_arcos_destacados:
                color = color_destacado
            elif tipoGrafo == "elevado":
                color = (
                    self.COLOR_PUENTE
                    if es_puente
                    else self.COLOR_ARCO_ELEVADO
                )
            elif tipoGrafo == "laberinto":
                color = (self.COLOR_ARCO_LABERINTO)

            pygame.draw.line(
                self.pantalla,
                color,
                p1,
                p2,
                3
            )

            texto_peso = self._obtener_etiqueta_arco(arco)

            punto_medio = (
                (p1[0] + p2[0]) // 2,
                (p1[1] + p2[1]) // 2
            )

            superficie = self.fuente_pesos.render(
                texto_peso, True, self.BLANCO
            )

            rect_texto = superficie.get_rect(
                center=punto_medio
            )

            self.pantalla.blit(superficie, rect_texto)


        for vertice in vertices:

            posicion = posiciones[vertice.id]

            color = self.COLORES_VERTICES.get(
                vertice.tipo, self.GRIS
            )

            pygame.draw.circle(
                self.pantalla,
                color,
                posicion,
                self.RADIO_VERTICE
            )

            pygame.draw.circle(
                self.pantalla,
                self.BLANCO,
                posicion,
                self.RADIO_VERTICE,
                2
            )
            if (tipoGrafo == "elevado" and self.estadoBatalla is not None and self.torreSeleccionada == vertice.id):
                pygame.draw.circle(
                    self.pantalla,
                    (230, 90, 203),
                    posicion,
                    self.RADIO_VERTICE + 7,
                    3
                )

            if (tipoGrafo == "elevado" and self.estadoBatalla is not None and vertice.id in self.estadoBatalla.torres):
                self._dibujar_torre(posicion)

            if vertice.id in ids_vertices_destacados:
                pygame.draw.circle(
                    self.pantalla,
                    (245, 190, 60),
                    posicion,
                    self.RADIO_VERTICE + 5,
                    3
                )

            etiqueta = self.fuente_secundaria.render(
                str(vertice.id), True, self.BLANCO
            )

            self.pantalla.blit(
                etiqueta,
                (posicion[0] + 15, posicion[1] - 10)
            )
        return posiciones

    def _calcular_posiciones(self, vertices, area):

        min_x = min(v.posX for v in vertices)
        max_x = max(v.posX for v in vertices)

        min_y = min(v.posY for v in vertices)
        max_y = max(v.posY for v in vertices)

        rango_x = max_x - min_x
        rango_y = max_y - min_y

        posiciones = {}

        for vertice in vertices:

            # Normalización horizontal
            if rango_x == 0:
                x = area.centerx
            else:
                proporcion_x = (
                    (vertice.posX - min_x) / rango_x
                )
                x = area.x + proporcion_x * area.width

            # Normalización vertical
            if rango_y == 0:
                y = area.centery
            else:
                proporcion_y = (
                    (vertice.posY - min_y) / rango_y
                )
                y = area.bottom - proporcion_y * area.height

            posiciones[vertice.id] = (int(x), int(y))

        return posiciones

    def _obtener_etiqueta_arco(self, arco):

        # Arcos del grafo elevado
        if hasattr(arco, "tPie"):

            etiqueta = f"P:{arco.tPie} M:{arco.tMoto}"

            if isinstance(arco, Puente):
                etiqueta += f" ({arco.resisActual}/{arco.resisMax})"

            return etiqueta

        # Arcos del laberinto
        if hasattr(arco, "obtenerTiempoRecorrido"):
            tiempo = arco.obtenerTiempoRecorrido()

            return (
                f"L:{arco.longitud:g} "
                f"V:{arco.velocidad:g} "
                f"T:{tiempo:.1f}s"
            )

        return ""

    def _texto(self, contenido, x, y, color, fuente):

        superficie = fuente.render(
            contenido, True, color
        )

        self.pantalla.blit(superficie, (x, y))

    
    def procesar_click(self, posicion):
        if self.renderizadoAereo.abierto:
            id_helicoptero = self.renderizadoAereo.procesar_click(posicion)
            if id_helicoptero is not None:
                self.helicopteroSeleccionado = id_helicoptero
                self.modoTransporteAereo = True
                self.soldadosSeleccionados.clear()
                return ("seleccionar_helicoptero", id_helicoptero)
            return None
        
        if self.renderizadoCompra.abierto:
            return self.renderizadoCompra.procesar_click(posicion)

        if self.vista_actual == "info":
            self.iniciarEdicionInfo(posicion)

        if ("Cancelar aéreo" in self.botones_accion and self.botones_accion["Cancelar aéreo"].collidepoint(posicion) and self.modoTransporteAereo):
            self.soldadosSeleccionados.clear()
            self.helicopteroSeleccionado = None
            self.modoTransporteAereo = False
            self.torreSeleccionada = None
            return "cancelar_transporte_aereo"
        if (
            self.estadoBatalla is not None
            and self.estadoBatalla.estado == "EN_CURSO"
            and self.vista_actual in ("2d", "isometrica")
        ):
            soldado = self.seleccionarSoldado(posicion)

            if soldado is None and self.soldadosSeleccionados:
                torre = self.seleccionarTorre(posicion)

                if torre is not None:
                    return ("seleccionar_torre", torre)
        if ("Comprar" in self.botones_accion and self.botones_accion["Comprar"].collidepoint(posicion) and self.estadoBatalla is not None and self.estadoBatalla.estado == "EN_CURSO"):
            self.renderizadoCompra.abierto = True
            return None
        if ("Helicóptero" in self.botones_accion and self.botones_accion["Helicóptero"].collidepoint(posicion) and self.estadoBatalla is not None and self.estadoBatalla.estado == "EN_CURSO"):
            self.renderizadoAereo.abrir()
            return None
        if (self.arbolMinimo is not None and self.estadoBatalla is None and self.botonIniciarBatalla.collidepoint(posicion)):
            return "iniciar_batalla"
        for opcion, rectangulo in self.opciones_menu.items():
            if rectangulo.collidepoint(posicion):
                self.vista_actual = opcion
                return
        if (self.vista_actual == "planificacion" and self.botonCalcularPlanificacion.collidepoint(posicion)):
            return "calcular_planificacion"
        


    def _dibujar_menu(self):

        ancho, alto = self.pantalla.get_size()

        pygame.draw.rect(
            self.pantalla,
            (30, 35, 45),
            pygame.Rect(0, 0, 200, alto)
        )

        self._texto(
            "Escenario",
            20, 30,
            (245, 190, 60),
            self.fuente
        )

        self._texto(
            "VISUALIZACION",
            20, 90,
            self.GRIS,
            self.fuente_secundaria
        )

        etiquetas = {
            "2d": "Grafos 2D",
            "isometrica": "Vista isometrica",
            "planificacion": "Planificación",
            "info": "Info",
        }

        for opcion, rectangulo in self.opciones_menu.items():

            seleccionado = self.vista_actual == opcion

            fondo = (
                (65, 85, 110)
                if seleccionado
                else (30, 35, 45)
            )

            color_texto = (
                self.BLANCO
                if seleccionado
                else self.GRIS
            )

            pygame.draw.rect(
                self.pantalla,
                fondo,
                rectangulo,
                border_radius=7
            )

            self._texto(
                etiquetas[opcion],
                rectangulo.x + 12,
                rectangulo.y + 12,
                color_texto,
                self.fuente_secundaria
            )


    def _dibujar_vista_2d(self, area):
        margen = 20
        separacion = 20

        ancho_panel = (area.width - 2 * margen - separacion) // 2
        alto_panel = area.height - 2 * margen

        rect_ge = pygame.Rect(
            area.x + margen,
            area.y + margen,
            ancho_panel,
            alto_panel
        )

        rect_gm = pygame.Rect(
            area.x + margen + ancho_panel + separacion,
            area.y + margen,
            ancho_panel,
            alto_panel
        )

        pygame.draw.rect(
            self.pantalla,
            self.PANEL,
            rect_ge,
            border_radius=10
        )

        pygame.draw.rect(
            self.pantalla,
            self.PANEL,
            rect_gm,
            border_radius=10
        )

        self._texto(
            "Grafo elevado (GE)",
            rect_ge.x + 20,
            rect_ge.y + 15,
            (65, 145, 220),
            self.fuente
        )

        self._texto(
            "Grafo del laberinto (GM)",
            rect_gm.x + 20,
            rect_gm.y + 15,
            (65, 190, 130),
            self.fuente
        )

        self._texto(
            "Red de movimiento humano",
            rect_ge.x + 20,
            rect_ge.y + 48,
            self.GRIS,
            self.fuente_secundaria
        )

        self._texto(
            "Red de movimiento del convoy",
            rect_gm.x + 20,
            rect_gm.y + 48,
            self.GRIS,
            self.fuente_secundaria
        )

        posiciones_ge = self._dibujar_grafo(
            self.grafoElevado,
            "elevado",
            rect_ge,
            arcos_destacados=(self.arbolMinimo if self.estadoBatalla is None else None),
            vertices_destacados=(self.torresElegidas if self.estadoBatalla is None else None),
            color_destacado=(245, 190, 60),
        )
        self.posicionesTorres = {
            id_torre: posiciones_ge[id_torre]
            for id_torre in (self.estadoBatalla.torres if self.estadoBatalla else {})
        }

        if self.estadoBatalla is not None:
            base = next(vertice for vertice in self.grafoElevado.obtenerVertices() if vertice.tipo == TipoVertice.BASE)
            posicion_base = posiciones_ge[base.id]
            self.posicionesSoldados = self.renderizadoSoldados.dibujar(
                self.estadoBatalla.soldados.values(),
                posicion_base,
                posiciones_ge,
                self.estadoBatalla.operacionesTransporte,
                self.soldadosSeleccionados
            )
            self.renderizadoAereo.dibujarOperaciones(
                self.estadoBatalla.operacionesAereas,
                posiciones_ge
            )
        arcos_ruta_convoy = []
        if self.estadoBatalla is not None:
            convoy = self.estadoBatalla.convoy
            vertices_ruta = [convoy.vertice_actual] + [vertice for vertice in convoy.ruta_actual if vertice.id != convoy.vertice_actual.id]

            for i in range(len(vertices_ruta) - 1):
                id_origen = vertices_ruta[i].id
                id_destino = vertices_ruta[i + 1].id
                if id_origen == id_destino:
                    continue
                arco = self.grafoLaberinto.obtenerArco(id_origen, id_destino)
                arcos_ruta_convoy.append(arco)

        self._dibujar_grafo(
        self.grafoLaberinto,
        "laberinto",
        rect_gm,
        arcos_destacados=(
            self.corredoresCubiertos
            if self.estadoBatalla is None
            else arcos_ruta_convoy
        ),
        color_destacado=(245, 190, 60)
    )
        if self.estadoBatalla is not None:
            area_grafo = pygame.Rect(
                rect_gm.x + 30,
                rect_gm.y + 100,
                rect_gm.width - 60,
                rect_gm.height - 130
            )

            self.renderizadoConvoy.dibujar(
                self.estadoBatalla.convoy,
                self.grafoLaberinto.obtenerVertices(),
                area_grafo
            )

            self._dibujar_eventos_combate(
                lambda x, y: self.renderizadoConvoy._calcularPosicionPantalla(
                    x,
                    y,
                    self.grafoLaberinto.obtenerVertices(),
                    area_grafo
                )
            )
    
    def _dibujar_vista_isometrica(self, area):

        vertices_ge = self.grafoElevado.obtenerVertices()
        vertices_gm = self.grafoLaberinto.obtenerVertices()

        todos = vertices_ge + vertices_gm

        if not todos:
            return

        # Both graphs share the same coordinate system.
        min_x = min(v.posX for v in todos)
        max_x = max(v.posX for v in todos)
        min_y = min(v.posY for v in todos)
        max_y = max(v.posY for v in todos)

        # Isometric projection of the four corners of the space
        esquinas = [
            (min_x, min_y),
            (max_x, min_y),
            (max_x, max_y),
            (min_x, max_y)
        ]

        proyectadas = [
            (
                (x - y) * 0.8660254,
                (x + y) * 0.5
            )
            for x, y in esquinas
        ]

        min_px = min(p[0] for p in proyectadas)
        max_px = max(p[0] for p in proyectadas)

        min_py = min(p[1] for p in proyectadas)
        max_py = max(p[1] for p in proyectadas)

        rango_x = max(max_px - min_px, 1)
        rango_y = max(max_py - min_py, 1)

        separacion_niveles = min(130, area.height * 0.20)

        espacio_ancho = area.width - 120
        espacio_alto = area.height - 150 - separacion_niveles

        escala = min(
            espacio_ancho / rango_x,
            espacio_alto / rango_y
        )

        alto_total = rango_y * escala + separacion_niveles

        origen_x = area.centerx - (rango_x * escala) / 2
        origen_y = area.y + (area.height - alto_total) / 2

        def proyectar(x, y, nivel):

            px = (x - y) * 0.8660254
            py = (x + y) * 0.5

            pantalla_x = origen_x + (px - min_px) * escala

            pantalla_y = (
                origen_y
                + (py - min_py) * escala
                + nivel
            )

            return int(pantalla_x), int(pantalla_y)

        # Draw the plans
        esquinas_gm = [
            proyectar(x, y, separacion_niveles)
            for x, y in esquinas
        ]
        esquinas_ge = [
            proyectar(x, y, 0)
            for x, y in esquinas
        ]

        pygame.draw.polygon(
            self.pantalla,
            (35, 65, 55),
            esquinas_gm
        )
        pygame.draw.polygon(
            self.pantalla,
            (42, 65, 85),
            esquinas_ge
        )

        # Connect the four corners of both planes
        for esquina_ge, esquina_gm in zip(esquinas_ge, esquinas_gm):
            pygame.draw.line(
                self.pantalla,
                (65, 95, 125),
                esquina_ge,
                esquina_gm,
                1
            )

        # Lower contour
        pygame.draw.polygon(
            self.pantalla,
            (65, 105, 85),
            esquinas_gm,
            1
        )

        # Upper contour
        pygame.draw.polygon(
            self.pantalla,
            (95, 155, 215),
            esquinas_ge,
            2
        )

        self._texto(
            "SUPERFICIE - GE",
            area.x + 20,
            area.y + 15,
            (100, 170, 235),
            self.fuente
        )

        self._texto(
            "SUBTERRANEO - GM",
            area.x + 20,
            area.y + 48,
            (100, 210, 145),
            self.fuente
        )

        # Draw both graphs using the same projection
        self._dibujar_grafo_isometrico(
            self.grafoLaberinto,
            "laberinto",
            proyectar,
            separacion_niveles,
            arcos_destacados=(self.corredoresCubiertos if self.estadoBatalla is None else None),
            color_destacado=(70, 210, 190)
        )
        posiciones_ge = self._dibujar_grafo_isometrico(
            self.grafoElevado,
            "elevado",
            proyectar,
            0,
            arcos_destacados=(self.arbolMinimo if self.estadoBatalla is None else None),
            vertices_destacados=(self.torresElegidas if self.estadoBatalla is None else None),
            color_destacado=(245, 190, 60)
        )
        self.posicionesTorres = {
            id_torre: posiciones_ge[id_torre]
            for id_torre in (self.estadoBatalla.torres if self.estadoBatalla else {})
        }

        if self.estadoBatalla is not None:
            base = next(vertice for vertice in self.grafoElevado.obtenerVertices() if vertice.tipo == TipoVertice.BASE)
            posicion_base = posiciones_ge[base.id]
            self.posicionesSoldados = self.renderizadoSoldados.dibujar(
                self.estadoBatalla.soldados.values(),
                posicion_base,
                posiciones_ge,
                self.estadoBatalla.operacionesTransporte,
                self.soldadosSeleccionados
            )
            self.renderizadoAereo.dibujarOperaciones(
                self.estadoBatalla.operacionesAereas,
                posiciones_ge
            )
        if self.estadoBatalla is not None:
            self.renderizadoConvoy.dibujar(
                self.estadoBatalla.convoy,
                proyectar=lambda x, y: proyectar(
                    x, y, separacion_niveles
                )
            )
            self._dibujar_eventos_combate(
                lambda x, y: proyectar(x, y, separacion_niveles)
            )


    def _dibujar_grafo_isometrico(self, grafo, tipoGrafo, proyectar, nivel, arcos_destacados=None, vertices_destacados=None, color_destacado=(245, 190, 60)):

        vertices = grafo.obtenerVertices()
        arcos = grafo.obtenerArcos()

        ids_arcos_destacados = {
            id(arco) for arco in (arcos_destacados or [])
        }

        ids_vertices_destacados = set(vertices_destacados or [])

        posiciones = {}

        for vertice in vertices:
            posiciones[vertice.id] = proyectar(
                vertice.posX,
                vertice.posY,
                nivel
            )

        for arco in arcos:

            v1 = arco.vertices[0]
            v2 = arco.vertices[1]

            p1 = posiciones[v1.id]
            p2 = posiciones[v2.id]

            es_puente = isinstance(arco, Puente)

            if es_puente and arco.resisActual <= 0:
                color = (15, 15, 18)
            elif id(arco) in ids_arcos_destacados:
                color = (color_destacado)
            elif tipoGrafo == "elevado":
                color = (
                    self.COLOR_PUENTE
                    if es_puente
                    else self.COLOR_ARCO_ELEVADO
                )
            elif tipoGrafo == "laberinto":
                color = (self.COLOR_ARCO_LABERINTO)

            pygame.draw.line(
                self.pantalla,
                color,
                p1,
                p2,
                3
            )

            etiqueta = self._obtener_etiqueta_arco(arco)

            punto_medio = (
                (p1[0] + p2[0]) // 2,
                (p1[1] + p2[1]) // 2
            )

            superficie = self.fuente_pesos.render(
                etiqueta,
                True,
                self.BLANCO
            )

            rect = superficie.get_rect(center=punto_medio)

            self.pantalla.blit(superficie, rect)
            
        for vertice in vertices:

            posicion = posiciones[vertice.id]

            color = self.COLORES_VERTICES.get(
                vertice.tipo,
                self.GRIS
            )

            pygame.draw.circle(
                self.pantalla,
                color,
                posicion,
                self.RADIO_VERTICE
            )

            pygame.draw.circle(
                self.pantalla,
                self.BLANCO,
                posicion,
                self.RADIO_VERTICE,
                2
            )
            if (tipoGrafo == "elevado" and self.estadoBatalla is not None and self.torreSeleccionada == vertice.id):
                pygame.draw.circle(
                    self.pantalla,
                    (230, 90, 203),
                    posicion,
                    self.RADIO_VERTICE + 7,
                    3
                )

            if (tipoGrafo == "elevado" and self.estadoBatalla is not None and vertice.id in self.estadoBatalla.torres):
                self._dibujar_torre(posicion)

            if vertice.id in ids_vertices_destacados:
                pygame.draw.circle(
                    self.pantalla,
                    (245, 190, 60),
                    posicion,
                    self.RADIO_VERTICE + 5,
                    3
                )

            etiqueta = self.fuente_secundaria.render(
                f"{vertice.tipo.value} {vertice.id}",
                True,
                self.BLANCO
            )

            self.pantalla.blit(
                etiqueta,
                (posicion[0] + 15, posicion[1] - 10)
            )
        return posiciones

    def actualizarPlanificacion(self, arbolMinimo, torresElegidas, corredoresCubiertos):
        self.arbolMinimo = arbolMinimo
        self.torresElegidas = torresElegidas
        self.corredoresCubiertos = corredoresCubiertos

    
    def _dibujar_planificacion(self, area):
        self._texto(
            "Planificación defensiva",
            area.x + 30,
            area.y + 30,
            self.BLANCO,
            self.fuente
        )

        # Planning calculation button
        self.botonCalcularPlanificacion = pygame.Rect(
            area.x + 30,
            area.y + 350,
            260,
            48
        )

        color_boton = (
            (75, 145, 210)
            if self.botonCalcularPlanificacion.collidepoint(pygame.mouse.get_pos())
            else (55, 115, 180)
        )

        pygame.draw.rect(
            self.pantalla,
            color_boton,
            self.botonCalcularPlanificacion,
            border_radius=8
        )

        texto_boton = (
            "Calcular planificación"
            if self.arbolMinimo is None
            else "Recalcular planificación"
        )

        superficie_texto = self.fuente_secundaria.render(
            texto_boton,
            True,
            self.BLANCO
        )

        rect_texto = superficie_texto.get_rect(
            center=self.botonCalcularPlanificacion.center
        )

        self.pantalla.blit(superficie_texto, rect_texto)

        if self.arbolMinimo is None:
            self._texto(
                "La planificación aún no ha sido calculada.",
                area.x + 30,
                area.y + 90,
                self.GRIS,
                self.fuente_secundaria
            )
            return
        
        area_arbol = pygame.Rect(
            area.x + 390,
            area.y + 90,
            area.width - 420,
            area.height - 120
        )
        self.renderizadorArbol.dibujar(
            self.arbolMinimo,
            self.grafoElevado,
            area_arbol
        )

        total_arcos = len(self.arbolMinimo)
        total_torres = len(self.torresElegidas)
        total_cubiertos = len(self.corredoresCubiertos)
        total_corredores = len(self.grafoLaberinto.obtenerArcos())

        porcentaje = (
            total_cubiertos / total_corredores * 100
            if total_corredores > 0
            else 0
        )

        self._texto(
            f"Arcos del árbol mínimo: {total_arcos}",
            area.x + 30,
            area.y + 100,
            self.BLANCO,
            self.fuente_secundaria
        )

        self._texto(
            f"Torres seleccionadas: {total_torres}",
            area.x + 30,
            area.y + 145,
            self.BLANCO,
            self.fuente_secundaria
        )

        self._texto(
            f"Identificadores: {', '.join(map(str, self.torresElegidas))}",
            area.x + 30,
            area.y + 190,
            self.BLANCO,
            self.fuente_secundaria
        )

        self._texto(
            f"Corredores cubiertos: {total_cubiertos}/{total_corredores}",
            area.x + 30,
            area.y + 235,
            self.BLANCO,
            self.fuente_secundaria
        )

        self._texto(
            f"Cobertura: {porcentaje:.1f}%",
            area.x + 30,
            area.y + 280,
            (65, 190, 130),
            self.fuente_secundaria
        )

    def _dibujar_torre(self, posicion):
        rect = self.imagenTorre.get_rect(midbottom=posicion)
        self.pantalla.blit(self.imagenTorre, rect)
        self.imagenTorre.set_alpha(255)

    def actualizarEstadoBatalla(self, estadoBatalla):
        self.estadoBatalla = estadoBatalla

    def _dibujar_barra_inferior(self, ancho, alto):
        """Draws compact battle statistics and action placeholders."""
        x = 200
        y = alto - self.ALTURA_BARRA_INFERIOR
        ancho_barra = max(0, ancho - x)

        if ancho_barra <= 0 or alto <= 0:
            return

        barra = pygame.Rect(
            x,
            y,
            ancho_barra,
            self.ALTURA_BARRA_INFERIOR
        )

        pygame.draw.rect(
            self.pantalla,
            (30, 35, 45),
            barra
        )
        pygame.draw.line(
            self.pantalla,
            (65, 75, 90),
            (barra.left, barra.top),
            (barra.right, barra.top),
            2
        )

        en_curso = (
            self.estadoBatalla is not None
            and getattr(self.estadoBatalla, "estado", None) == "EN_CURSO"
        )
        estado_texto = "EN CURSO" if en_curso else (
            "LISTA PARA INICIAR"
            if self.arbolMinimo is not None
            else "SIN PLANIFICAR"
        )

        self._texto(
            estado_texto,
            barra.x + 16,
            barra.y + 10,
            (100, 210, 145) if en_curso else self.GRIS,
            self.fuente_secundaria
        )
        if self.arbolMinimo is not None and self.estadoBatalla is None:
            self.botonIniciarBatalla = pygame.Rect(
                barra.right - 164,
                barra.y + 7,
                150,
                32
            )
            color_boton = (
                (75, 175, 115)
                if self.botonIniciarBatalla.collidepoint(pygame.mouse.get_pos())
                else (55, 145, 95)
            )
            pygame.draw.rect(
                self.pantalla,
                color_boton,
                self.botonIniciarBatalla,
                border_radius=7
            )
            superficie_texto = self.fuente_secundaria.render(
                "Iniciar partida",
                True,
                self.BLANCO
            )
            self.pantalla.blit(
                superficie_texto,
                superficie_texto.get_rect(
                    center=self.botonIniciarBatalla.center
                )
            )
        presupuesto_texto = "—"
        tiempo_texto = "00:00"
        maquinas_texto = "—"
        soldados_texto = "—"

        if self.estadoBatalla is not None:
            saldo = self.estadoBatalla.presupuesto.saldo
            presupuesto_texto = f"${saldo:,.0f}".replace(",", ".")

            tiempo = self.estadoBatalla.tiempo

            minutos = int(tiempo) // 60
            segundos = int(tiempo) % 60
            tiempo_texto = f"{minutos:02d}:{segundos:02d}"

            maquinas_eliminadas = 0
            maquinas_total = self.estadoBatalla.convoy.maquinas
            for maquina in maquinas_total:
                if maquina.eliminada:
                    maquinas_eliminadas +=1
            maquinas_texto = f"{maquinas_eliminadas}/{len(maquinas_total)}"

            soldados_texto = f"{len(self.estadoBatalla.soldados)}"

        estadisticas = [
            ("PRESUPUESTO", presupuesto_texto),
            ("TIEMPO", tiempo_texto),
            ("MÁQUINAS ELIMINADAS", maquinas_texto),
            ("SOLDADOS", soldados_texto)
        ]

        ancho_estadistica = min(145, max(95, (ancho_barra - 360) // 4))
        inicio_x = barra.x + 16
        y_datos = barra.y + 39

        for indice, (titulo, valor) in enumerate(estadisticas):
            x_dato = inicio_x + indice * ancho_estadistica
            self._texto(
                titulo,
                x_dato,
                y_datos,
                self.GRIS,
                self.fuente_pesos
            )
            self._texto(
                valor,
                x_dato,
                y_datos + 19,
                self.BLANCO,
                self.fuente_secundaria
            )

        # Compact action placeholders; wiring them comes with the operations.
        acciones = ["Comprar", "Cancelar aéreo" if self.modoTransporteAereo else "Helicóptero"]
        ancho_boton = 105
        alto_boton = 34
        separacion = 8
        total_acciones = (
            len(acciones) * ancho_boton
            + (len(acciones) - 1) * separacion
        )
        x_acciones = barra.right - total_acciones - 14
        y_acciones = barra.y + 39
        self.botones_accion = {}
        for indice, etiqueta in enumerate(acciones):
            rect = pygame.Rect(
                x_acciones + indice * (ancho_boton + separacion),
                y_acciones,
                ancho_boton,
                alto_boton
            )
            self.botones_accion[etiqueta] = rect
            pygame.draw.rect(
                self.pantalla,
                (48, 54, 66),
                rect,
                border_radius=6
            )
            pygame.draw.rect(
                self.pantalla,
                (75, 82, 96),
                rect,
                1,
                border_radius=6
            )
            color_texto = (self.BLANCO if en_curso else (115, 120, 130))
            superficie = self.fuente_pesos.render(
                etiqueta,
                True,
                color_texto
            )
            self.pantalla.blit(
                superficie,
                superficie.get_rect(center=rect.center)
            )

    def seleccionarSoldado(self, posicion):
        x_click, y_click = posicion

        for id_soldado, (x, y) in self.posicionesSoldados.items():
            distancia_cuadrada = (
                (x_click - x) ** 2 +
                (y_click - y) ** 2
            )

            if distancia_cuadrada <= self.renderizadoSoldados.RADIO_SOLDADO ** 2:
                if id_soldado in self.soldadosSeleccionados:
                    self.soldadosSeleccionados.remove(id_soldado)
                else:
                    self.soldadosSeleccionados.add(id_soldado)

                return id_soldado

        return None

    def seleccionarTorre(self, posicion):
        x_click, y_click = posicion

        for id_torre, (x, y) in self.posicionesTorres.items():
            distancia_cuadrada = (
                (x_click - x) ** 2 +
                (y_click - y) ** 2
            )

            if distancia_cuadrada <= self.RADIO_VERTICE ** 2:
                self.torreSeleccionada = id_torre
                return id_torre

        self.torreSeleccionada = None
        return None

    def actualizarCombate(self, dt, eventos):
        self.renderizadoCombate.actualizar(dt)
        self.eventosCombatePendientes.extend(eventos)

    def _dibujar_eventos_combate(self, proyectar_destino):
        if self.estadoBatalla is None:
            return

        for evento in self.eventosCombatePendientes:
            soldado = self.estadoBatalla.soldados.get(
                evento["soldado_id"]
            )

            if soldado is None or soldado.torre_asignada is None:
                continue

            id_torre = soldado.torre_asignada.vertice.id
            origen = self.posicionesTorres.get(id_torre)

            if origen is None:
                continue

            destino = proyectar_destino(*evento["destino"])

            self.renderizadoCombate.agregarProyectil(
                origen,
                destino,
                evento["especialidad"]
            )

        self.eventosCombatePendientes.clear()
        self.renderizadoCombate.dibujar()

    def _dibujar_info(self, area):
        margen = 20
        ancho_general = min(390, int(area.width * 0.40))
        self.camposInfo = {}

        panel_general = pygame.Rect(
            area.x + margen,
            area.y + margen,
            ancho_general,
            area.height - 2 * margen
        )

        panel_helicopteros = pygame.Rect(
            panel_general.right + margen,
            area.y + margen,
            area.right - panel_general.right - 2 * margen,
            area.height - 2 * margen
        )

        pygame.draw.rect(
            self.pantalla,
            self.PANEL,
            panel_general,
            border_radius=10
        )

        pygame.draw.rect(
            self.pantalla,
            self.PANEL,
            panel_helicopteros,
            border_radius=10
        )

        editable = self.estadoBatalla is None

        self._texto(
            "Parámetros generales",
            panel_general.x + 20,
            panel_general.y + 18,
            self.BLANCO,
            self.fuente
        )

        self._texto(
            "Modifica los valores antes de iniciar la batalla.",
            panel_general.x + 20,
            panel_general.y + 52,
            self.GRIS,
            self.fuente_pesos
        )

        parametros = [
            ("K", "Máximo de torres", self.escenario.k, "int"),
            ("D0", "Tiempo de referencia", self.escenario.d0, "float"),
            ("alpha", "Penalización de peligro", self.escenario.alpha, "float"),
            (
                "puenteTiempoReconstruccion",
                "Tiempo de reconstrucción",
                self.escenario.puenteTiempoReconstruccion,
                "float"
            )
        ]

        y = panel_general.y + 95

        for clave, etiqueta, valor, tipo in parametros:
            self._dibujar_campo_info(
                ("general", clave),
                etiqueta,
                valor,
                panel_general.x + 20,
                y,
                panel_general.width - 40,
                editable
            )
            y += 76

        pygame.draw.line(
            self.pantalla,
            (65, 75, 90),
            (panel_general.x + 20, y),
            (panel_general.right - 20, y),
            1
        )

        y += 18

        self._texto(
            "Información del escenario",
            panel_general.x + 20,
            y,
            self.BLANCO,
            self.fuente_secundaria
        )
        y += 30

        enemigos = self.escenario.unidadesEnemigas

        informacion = [
            ("Beta", self.escenario.beta),
            ("Personal para reconstruir", self.escenario.puentePersonalRequerido),
            ("Presupuesto inicial", f"${self.escenario.presupuestoInicial:,.0f}"),
            ("Tanques", enemigos.get("tanques", 0)),
            ("Camiones", enemigos.get("camiones", 0)),
            ("Soldados robot", enemigos.get("soldadosRobot", 0))
        ]

        for etiqueta, valor in informacion:
            self._texto(
                f"{etiqueta}: {valor}",
                panel_general.x + 20,
                y,
                self.GRIS,
                self.fuente_secundaria
            )
            y += 25

        self._texto(
            "Helicópteros",
            panel_helicopteros.x + 20,
            panel_helicopteros.y + 18,
            self.BLANCO,
            self.fuente
        )

        self._texto(
            "Configuración individual de cada unidad aérea.",
            panel_helicopteros.x + 20,
            panel_helicopteros.y + 52,
            self.GRIS,
            self.fuente_pesos
        )

        helicópteros = self.escenario.helicopteros

        if not helicópteros:
            self._texto(
                "Este escenario no tiene helicópteros.",
                panel_helicopteros.x + 20,
                panel_helicopteros.y + 100,
                self.GRIS,
                self.fuente_secundaria
            )
            return

        separacion = 15
        ancho_tarjeta = (panel_helicopteros.width - 40 - separacion) // 2
        alto_tarjeta = 190

        for indice, datos in enumerate(helicópteros):
            columna = indice % 2
            fila = indice // 2

            x = panel_helicopteros.x + 20 + columna * (
                ancho_tarjeta + separacion
            )
            y = panel_helicopteros.y + 95 + fila * (
                alto_tarjeta + separacion
            )

            tarjeta = pygame.Rect(
                x,
                y,
                ancho_tarjeta,
                alto_tarjeta
            )

            pygame.draw.rect(
                self.pantalla,
                (42, 48, 61),
                tarjeta,
                border_radius=8
            )

            self._texto(
                f"Helicóptero {datos['id']}",
                tarjeta.x + 15,
                tarjeta.y + 12,
                (175, 130, 220),
                self.fuente_secundaria
            )

            campos = [
                ("velocidad", "Velocidad", datos["velocidad"]),
                ("costo", "Costo", datos["costo"]),
                ("usosMaximos", "Usos máximos", datos["usosMaximos"])
            ]

            for numero, (clave, etiqueta, valor) in enumerate(campos):
                self._dibujar_campo_info(
                    ("helicoptero", datos["id"], clave),
                    etiqueta,
                    valor,
                    tarjeta.x + 15,
                    tarjeta.y + 45 + numero * 43,
                    tarjeta.width - 30,
                    editable
                )

        if self.errorInfo:
            self._texto(
                self.errorInfo,
                panel_helicopteros.x + 20,
                panel_helicopteros.bottom - 25,
                (235, 100, 100),
                self.fuente_pesos
            )


    def _dibujar_campo_info(
        self,
        clave,
        etiqueta,
        valor,
        x,
        y,
        ancho,
        editable
    ):
        self._texto(
            etiqueta,
            x,
            y,
            self.GRIS,
            self.fuente_pesos
        )

        rect = pygame.Rect(x, y + 19, ancho, 32)
        self.camposInfo[clave] = rect

        activo = self.campoInfoActivo == clave

        color_fondo = (25, 30, 40) if editable else (38, 42, 50)
        color_borde = (
            (90, 160, 220)
            if activo
            else (75, 85, 100)
        )

        pygame.draw.rect(
            self.pantalla,
            color_fondo,
            rect,
            border_radius=5
        )

        pygame.draw.rect(
            self.pantalla,
            color_borde,
            rect,
            2 if activo else 1,
            border_radius=5
        )

        contenido = (
            self.textoCampoInfo
            if activo
            else str(valor)
        )

        self._texto(
            contenido,
            rect.x + 9,
            rect.y + 7,
            self.BLANCO if editable else self.GRIS,
            self.fuente_pesos
        )

    def iniciarEdicionInfo(self, posicion):
        if self.estadoBatalla is not None:
            return None

        for clave, rect in self.camposInfo.items():
            if rect.collidepoint(posicion):
                self.campoInfoActivo = clave
                self.textoCampoInfo = str(self._obtener_valor_info(clave))
                self.errorInfo = None
                pygame.key.start_text_input()
                return None

        self.campoInfoActivo = None
        self.textoCampoInfo = ""
        pygame.key.stop_text_input()
        return None


    def _obtener_valor_info(self, clave):
        if clave[0] == "general":
            return getattr(self.escenario, {
                "K": "k",
                "D0": "d0",
                "alpha": "alpha",
                "puenteTiempoReconstruccion": "puenteTiempoReconstruccion"
            }[clave[1]])

        datos = next(
            helicoptero
            for helicoptero in self.escenario.helicopteros
            if helicoptero["id"] == clave[1]
        )

        return datos[clave[2]]


    def procesar_texto_info(self, texto):
        if self.campoInfoActivo is None:
            return

        if texto.isprintable():
            self.textoCampoInfo += texto


    def procesar_tecla_info(self, evento):
        if self.campoInfoActivo is None:
            return None

        if evento.key == pygame.K_ESCAPE:
            self.campoInfoActivo = None
            self.textoCampoInfo = ""
            self.errorInfo = None
            pygame.key.stop_text_input()
            return None

        if evento.key == pygame.K_BACKSPACE:
            self.textoCampoInfo = self.textoCampoInfo[:-1]
            return None

        if evento.key != pygame.K_RETURN:
            return None

        clave = self.campoInfoActivo

        try:
            if not self.textoCampoInfo.strip():
                raise ValueError("El campo no puede estar vacío")

            es_entero = (
                clave == ("general", "K")
                or (
                    clave[0] == "helicoptero"
                    and clave[2] == "usosMaximos"
                )
            )

            valor = (
                int(self.textoCampoInfo)
                if es_entero
                else float(self.textoCampoInfo)
            )

            if clave[0] == "general":
                setters = {
                    "K": self.escenario.setK,
                    "D0": self.escenario.setD0,
                    "alpha": self.escenario.setAlpha,
                    "puenteTiempoReconstruccion":
                        self.escenario.setPuenteTiempoReconstruccion
                }

                setters[clave[1]](valor)

            else:
                id_helicoptero = clave[1]
                atributo = clave[2]

                setters = {
                    "velocidad": self.escenario.setVelocidadHelicoptero,
                    "costo": self.escenario.setCostoHelicoptero,
                    "usosMaximos": self.escenario.setUsosMaximosHelicoptero
                }

                setters[atributo](id_helicoptero, valor)

            requiere_replanificacion = (
                clave == ("general", "K")
                or clave == ("general", "D0")
            )

            if requiere_replanificacion:
                self.arbolMinimo = None
                self.torresElegidas = None
                self.corredoresCubiertos = None

            self.campoInfoActivo = None
            self.textoCampoInfo = ""
            self.errorInfo = None
            pygame.key.stop_text_input()

            return (
                "configuracion_actualizada",
                requiere_replanificacion
            )

        except ValueError as error:
            self.errorInfo = str(error)
            return None