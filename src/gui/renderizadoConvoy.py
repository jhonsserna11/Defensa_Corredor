from pathlib import Path

import pygame

from src.domain.Maquina import TipoMaquina

"""Renders enemy convoy machines as sprites in a compact formation."""
class RenderizadoConvoy:

    def __init__(self, pantalla):
        self.pantalla = pantalla

        ruta_imagenes = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "images"
        )
        self.tamano_sprite = 16
        self.sprites = {
            TipoMaquina.TANQUE: self._cargarSprite(
                ruta_imagenes / "tanque.png"
            ),
            TipoMaquina.CAMION: self._cargarSprite(
                ruta_imagenes / "camion.png"
            ),
            TipoMaquina.SOLDADO: self._cargarSprite(
                ruta_imagenes / "robot.png"
            ),
        }

    def _cargarSprite(self, ruta):
        imagen = pygame.image.load(str(ruta)).convert_alpha()

        return pygame.transform.smoothscale(
            imagen,
            (self.tamano_sprite, self.tamano_sprite)
        )

    def dibujar(self, convoy, vertices=None, area=None, proyectar=None):
        if convoy is None:
            return

        maquinas_vivas = [
            maquina for maquina in convoy.maquinas
            if maquina.esta_viva()
        ]

        if not maquinas_vivas:
            return

        x, y = convoy.obtenerPosicionInterpolada()

        if proyectar is not None:
            posicion = proyectar(x, y)
        else:
            posicion = self._calcularPosicionPantalla(
                x, y, vertices, area
            )

        self._dibujarFormacion(maquinas_vivas, posicion)

    def _dibujarFormacion(self, maquinas, centro):
        cantidad = len(maquinas)
        columnas = min(7, cantidad)
        filas = (cantidad + columnas - 1) // columnas

        inicio_x = centro[0] - ((columnas - 1) * self.tamano_sprite) // 2
        inicio_y = centro[1] - ((filas - 1) * self.tamano_sprite) // 2

        for indice, maquina in enumerate(maquinas):
            fila = indice // columnas
            columna = indice % columnas

            x = inicio_x + columna * self.tamano_sprite
            y = inicio_y + fila * self.tamano_sprite

            sprite = self.sprites[maquina.tipo]

            self.pantalla.blit(sprite, (x, y))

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
