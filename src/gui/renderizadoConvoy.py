
import pygame


"""
Handles the visual representation of the enemy convoy.
"""


class RenderizadoConvoy:

    def __init__(self, pantalla):
        self.pantalla = pantalla

        self.COLOR_CONVOY = (245, 90, 55)
        self.COLOR_BORDE = (255, 255, 255)
        self.COLOR_CENTRO = (35, 35, 35)

    def dibujar(self, convoy, vertices=None, area=None, proyectar=None):
        if convoy is None:
            return

        x, y = convoy.obtenerPosicionInterpolada()

        if proyectar is not None:
            posicion = proyectar(x, y)
        else:
            posicion = self._calcularPosicionPantalla(
                x, y, vertices, area
            )

        pygame.draw.circle(
            self.pantalla,
            self.COLOR_CONVOY,
            posicion,
            11
        )

        pygame.draw.circle(
            self.pantalla,
            self.COLOR_BORDE,
            posicion,
            11,
            2
        )

        pygame.draw.circle(
            self.pantalla,
            self.COLOR_CENTRO,
            posicion,
            4
        )

    def _calcularPosicionPantalla(self, x, y, vertices, area):
        if not vertices:
            return area.center

        min_x = min(v.posX for v in vertices)
        max_x = max(v.posX for v in vertices)
        min_y = min(v.posY for v in vertices)
        max_y = max(v.posY for v in vertices)

        rango_x = max_x - min_x
        rango_y = max_y - min_y

        if rango_x == 0:
            pantalla_x = area.centerx
        else:
            pantalla_x = area.x + (
                (x - min_x) / rango_x
            ) * area.width

        if rango_y == 0:
            pantalla_y = area.centery
        else:
            pantalla_y = area.bottom - (
                (y - min_y) / rango_y
            ) * area.height

        return int(pantalla_x), int(pantalla_y)
