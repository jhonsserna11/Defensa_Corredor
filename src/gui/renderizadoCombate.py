import math
import pygame

"""Renders visual projectiles and impact effects during combat."""
class RenderizadoCombate:

    DURACION_PROYECTIL = {
        "INFANTERIA": 0.16,
        "FRANCOTIRADOR": 0.22,
        "ARTILLERO": 0.38
    }

    COLORES = {
        "INFANTERIA": (255, 220, 100),
        "FRANCOTIRADOR": (100, 220, 255),
        "ARTILLERO": (255, 135, 65)
    }

    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.proyectiles = []

    def agregarProyectil(self, origen, destino, especialidad):
        if especialidad not in self.DURACION_PROYECTIL:
            return

        duracion = self.DURACION_PROYECTIL[especialidad]

        self.proyectiles.append({
            "origen": origen,
            "destino": destino,
            "especialidad": especialidad,
            "duracion": duracion,
            "transcurrido": 0.0
        })

    def actualizar(self, dt):
        for proyectil in self.proyectiles:
            proyectil["transcurrido"] += dt

        self.proyectiles = [
            proyectil
            for proyectil in self.proyectiles
            if proyectil["transcurrido"] < proyectil["duracion"] + 0.15
        ]

    def dibujar(self):
        for proyectil in self.proyectiles:
            self._dibujar_proyectil(proyectil)

    def _dibujar_proyectil(self, proyectil):
        origen = proyectil["origen"]
        destino = proyectil["destino"]
        especialidad = proyectil["especialidad"]

        duracion = proyectil["duracion"]
        transcurrido = proyectil["transcurrido"]

        progreso = min(transcurrido / duracion, 1.0)

        color = self.COLORES[especialidad]

        x = origen[0] + (destino[0] - origen[0]) * progreso
        y = origen[1] + (destino[1] - origen[1]) * progreso

        posicion = (int(x), int(y))

        if progreso < 1.0:
            self._dibujar_trazador(
                origen,
                posicion,
                color,
                especialidad
            )
        else:
            self._dibujar_impacto(
                destino,
                color,
                especialidad,
                transcurrido - duracion
            )

    def _dibujar_trazador(self, origen, posicion, color, especialidad):
        if especialidad == "ARTILLERO":
            pygame.draw.line(
                self.pantalla,
                color,
                origen,
                posicion,
                5
            )
            pygame.draw.circle(
                self.pantalla,
                (255, 220, 150),
                posicion,
                7
            )
        else:
            pygame.draw.line(
                self.pantalla,
                color,
                origen,
                posicion,
                2
            )
            pygame.draw.circle(
                self.pantalla,
                (255, 255, 255),
                posicion,
                3
            )

    def _dibujar_impacto(self, posicion, color, especialidad, tiempo):
        if especialidad != "ARTILLERO":
            pygame.draw.circle(
                self.pantalla,
                color,
                posicion,
                5
            )
            return

        progreso = min(tiempo / 0.15, 1.0)
        radio = int(5 + progreso * 22)

        pygame.draw.circle(
            self.pantalla,
            color,
            posicion,
            radio,
            3
        )

        pygame.draw.circle(
            self.pantalla,
            (255, 220, 150),
            posicion,
            max(2, radio // 3)
        )
