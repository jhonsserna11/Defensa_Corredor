import pygame
from pathlib import Path

"""Renders and manages the helicopter selection interface."""
class RenderizadoAereo:

    def __init__(self, pantalla, fuente, fuente_secundaria, fuente_pesos,
                 blanco, gris):
        self.pantalla = pantalla
        self.fuente = fuente
        self.fuente_secundaria = fuente_secundaria
        self.fuente_pesos = fuente_pesos

        self.blanco = blanco
        self.gris = gris

        self.abierto = False
        self.botonesHelicopteros = {}

        self.botonCancelar = pygame.Rect(0, 0, 110, 30)

        rutaHelicoptero = (
            Path(__file__).resolve().parent.parent
            / "assets" / "images" / "helicoptero.png"
        )

        imagenOriginal = pygame.image.load(
            str(rutaHelicoptero)
        ).convert_alpha()

        ancho, alto = imagenOriginal.get_size()
        factor = 64 / max(ancho, alto)

        nuevoTamano = (
            int(ancho * factor),
            int(alto * factor)
        )

        self.imagenHelicoptero = pygame.transform.smoothscale(
            imagenOriginal,
            nuevoTamano
        )

    def abrir(self):
        self.abierto = True

    def cerrar(self):
        self.abierto = False

    def dibujar(self, helicopteros):
        if not self.abierto:
            return

        ancho, alto = self.pantalla.get_size()

        superposicion = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        superposicion.fill((0, 0, 0, 175))
        self.pantalla.blit(superposicion, (0, 0))

        helicopteros = list(helicopteros.values())

        columnas = 2
        ancho_tarjeta = 270
        alto_tarjeta = 90
        separacion = 12

        filas = max(1, (len(helicopteros) + columnas - 1) // columnas)

        ancho_panel = columnas * ancho_tarjeta + (columnas + 1) * separacion
        alto_panel = 105 + filas * (alto_tarjeta + separacion)

        panel = pygame.Rect(
            0, 0,
            min(ancho_panel, ancho - 30),
            min(alto_panel, alto - 30)
        )
        panel.center = (ancho // 2, alto // 2)

        pygame.draw.rect(
            self.pantalla, (34, 39, 50), panel, border_radius=12
        )
        pygame.draw.rect(
            self.pantalla, (90, 110, 140), panel, 2, border_radius=12
        )

        titulo = self.fuente.render(
            "Seleccionar helicóptero", True, self.blanco
        )
        self.pantalla.blit(
            titulo,
            titulo.get_rect(center=(panel.centerx, panel.y + 30))
        )

        self.botonesHelicopteros = {}

        if not helicopteros:
            texto = self.fuente_secundaria.render(
                "No hay helicópteros configurados.",
                True,
                self.gris
            )
            self.pantalla.blit(
                texto,
                texto.get_rect(center=(panel.centerx, panel.centery))
            )

        for indice, helicoptero in enumerate(helicopteros):
            columna = indice % columnas
            fila = indice // columnas

            x = panel.x + separacion + columna * (ancho_tarjeta + separacion)
            y = panel.y + 65 + fila * (alto_tarjeta + separacion)

            tarjeta = pygame.Rect(x, y, ancho_tarjeta, alto_tarjeta)

            agotado = helicoptero.usosRealizados >= helicoptero.usosMaximos
            disponible = helicoptero.disponible and not agotado

            if disponible:
                fondo = (48, 75, 65)
                color_estado = (100, 220, 145)
                estado = "DISPONIBLE"
            elif agotado:
                fondo = (75, 48, 48)
                color_estado = (230, 110, 110)
                estado = "USOS AGOTADOS"
            else:
                fondo = (65, 65, 72)
                color_estado = (230, 185, 95)
                estado = "EN VUELO"

            pygame.draw.rect(
                self.pantalla, fondo, tarjeta, border_radius=8
            )
            pygame.draw.rect(
                self.pantalla, color_estado, tarjeta, 2, border_radius=8
            )

            self._texto(
                f"Helicóptero {helicoptero.id}",
                tarjeta.x + 12, tarjeta.y + 8,
                self.blanco, self.fuente_secundaria
            )

            self._texto(
                f"Vel: {helicoptero.velocidad:g} | Costo: ${helicoptero.costo:g}",
                tarjeta.x + 12, tarjeta.y + 30,
                self.gris, self.fuente_pesos
            )

            self._texto(
                f"Usos: {helicoptero.usosRealizados}/{helicoptero.usosMaximos}",
                tarjeta.x + 12, tarjeta.y + 48,
                self.gris, self.fuente_pesos
            )

            self._texto(
                estado,
                tarjeta.x + 12, tarjeta.y + 67,
                color_estado, self.fuente_pesos
            )

            if disponible:
                self.botonesHelicopteros[helicoptero.id] = tarjeta

        self.botonCancelar = pygame.Rect(
            panel.right - 125,
            panel.bottom - 40,
            110,
            28
        )

        pygame.draw.rect(
            self.pantalla,
            (125, 55, 55),
            self.botonCancelar,
            border_radius=6
        )

        texto = self.fuente_pesos.render(
            "Cancelar",
            True,
            self.blanco
        )

        self.pantalla.blit(
            texto,
            texto.get_rect(center=self.botonCancelar.center)
        )

    def procesar_click(self, posicion):
        if not self.abierto:
            return None

        if self.botonCancelar.collidepoint(posicion):
            self.cerrar()
            return "cancelar"

        for id_helicoptero, rectangulo in self.botonesHelicopteros.items():
            if rectangulo.collidepoint(posicion):
                self.cerrar()
                return id_helicoptero

        return None

    def _texto(self, contenido, x, y, color, fuente):
        superficie = fuente.render(contenido, True, color)
        self.pantalla.blit(superficie, (x, y))

    def dibujarOperaciones(self, operacionesAereas, posiciones_ge):
        for operacion in operacionesAereas.values():
            origen = operacion.origen_vuelo
            destino = operacion.destino_vuelo

            if origen.id not in posiciones_ge or destino.id not in posiciones_ge:
                continue

            x1, y1 = posiciones_ge[origen.id]
            x2, y2 = posiciones_ge[destino.id]

            progreso = max(0.0, min(1.0, operacion.progreso_vuelo))

            x = x1 + (x2 - x1) * progreso
            y = y1 + (y2 - y1) * progreso

            rect = self.imagenHelicoptero.get_rect(
                center=(round(x), round(y))
            )

            self.pantalla.blit(self.imagenHelicoptero, rect)

            cantidad = len(operacion.helicoptero.soldados_transportados)

            for i in range(cantidad):
                separacion = 12
                inicio_x = x - ((cantidad - 1) * separacion) / 2

                posicion = (
                    round(inicio_x + i * separacion),
                    round(y + rect.height / 2 + 7)
                )

                pygame.draw.circle(
                    self.pantalla,
                    (245, 190, 60),
                    posicion,
                    4
                )