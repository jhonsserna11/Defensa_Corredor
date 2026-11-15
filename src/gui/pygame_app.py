
import pygame
import ctypes

from src.gui.renderizado import Renderizado


class PygameApp:

    FPS = 60

    def __init__(self, controlador):
        pygame.init()

        self.pantalla = pygame.display.set_mode(
            (1200, 700),
            pygame.RESIZABLE
        )

        pygame.display.set_caption(
            "La derrota del dictador General P. Tardo"
        )

        # Maximizar ventana conservando la barra de Windows
        ventana = pygame.display.get_wm_info()["window"]

        ctypes.windll.user32.ShowWindow(
            ventana,
            3  # SW_MAXIMIZE
        )

        self.reloj = pygame.time.Clock()
        self.ejecutando = True

        self.controlador = controlador

        self.renderizado = Renderizado(
            self.pantalla,
            controlador.grafoElevado,
            controlador.grafoLaberinto
        )

    def ejecutar(self):

        while self.ejecutando:

            dt = self.reloj.tick(self.FPS) / 1000.0

            self._procesar_eventos()

            self.controlador.actualizar(dt)

            self.renderizado.dibujar()

            pygame.display.flip()

        pygame.quit()

    def _procesar_eventos(self):

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                self.ejecutando = False

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:
                    self.renderizado.procesar_click(evento.pos)

            elif evento.type == pygame.VIDEORESIZE:
                self.pantalla = pygame.display.get_surface()
                self.renderizado.pantalla = self.pantalla
