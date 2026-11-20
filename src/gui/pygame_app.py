import pygame
import ctypes
import tkinter as tk
from tkinter import filedialog

from src.controllers.escenario_controlador import escenario_controlador
from src.controllers.Simulacion_controlador import SimulacionControlador
from src.gui.renderizado import Renderizado


class PygameApp:

    FPS = 60

    def __init__(self):
        pygame.init()

        self.pantalla = pygame.display.set_mode((1200, 700), pygame.RESIZABLE)
        pygame.display.set_caption("La derrota del dictador General P. Tardo")

        ventana = pygame.display.get_wm_info()["window"]
        ctypes.windll.user32.ShowWindow(ventana, 3)

        self.reloj = pygame.time.Clock()
        self.ejecutando = True

        # Scenario components
        self.escenario_controlador = escenario_controlador()
        self.controlador = None
        self.renderizado = None

        # Interface elements
        self.fuente = pygame.font.SysFont("Arial", 28)
        self.fuenteMensaje = pygame.font.SysFont("Arial", 20)

        self.botonCargar = pygame.Rect(0, 0, 260, 65)
        self.mensajeEstado = "Select a JSON scenario to start."

    def ejecutar(self):
        while self.ejecutando:
            dt = self.reloj.tick(self.FPS) / 1000.0

            self._procesar_eventos()

            if self.controlador is not None:
                self.controlador.actualizar(dt)
                self.renderizado.dibujar()
                self._dibujarMensajeEstado()
            else:
                self._dibujarPantallaInicial()

            pygame.display.flip()

        pygame.quit()

    def _procesar_eventos(self):
        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                self.ejecutando = False

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:

                    if self.renderizado is not None:
                        self.renderizado.procesar_click(evento.pos)

                    elif self.botonCargar.collidepoint(evento.pos):
                        self._seleccionarEscenario()

            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_l:
                    self._seleccionarEscenario()

            elif evento.type == pygame.VIDEORESIZE:
                self.pantalla = pygame.display.get_surface()

                if self.renderizado is not None:
                    self.renderizado.pantalla = self.pantalla

    def _seleccionarEscenario(self):
        # Open the system file dialog
        ventana = tk.Tk()
        ventana.withdraw()
        ventana.attributes("-topmost", True)

        try:
            rutaArchivo = filedialog.askopenfilename(
                title="Select a scenario",
                filetypes=[("JSON files", "*.json")]
            )
        finally:
            ventana.destroy()

        # Do nothing if the user cancels the selection
        if not rutaArchivo:
            return

        try:
            # Load and construct the new scenario
            escenario = self.escenario_controlador.cargarEscenario(rutaArchivo)

            # Initialize the new simulation and renderer
            nuevoControlador = SimulacionControlador(
                escenario["grafoElevado"],
                escenario["grafoLaberinto"]
            )

            nuevoRenderizado = Renderizado(
                self.pantalla,
                escenario["grafoElevado"],
                escenario["grafoLaberinto"]
            )

            # Update the application only after successful construction
            self.controlador = nuevoControlador
            self.renderizado = nuevoRenderizado

            self.mensajeEstado = "Scenario loaded successfully."

        except Exception as error:
            self.mensajeEstado = f"Scenario loading failed: {error}"

    def _dibujarPantallaInicial(self):
        self.pantalla.fill((25, 30, 40))

        titulo = self.fuente.render(
            "La derrota del dictador General P. Tardo",
            True,
            (255, 255, 255)
        )

        subtitulo = self.fuenteMensaje.render(
            "Load a scenario to begin the simulation.",
            True,
            (190, 190, 190)
        )

        self.pantalla.blit(
            titulo,
            titulo.get_rect(center=(self.pantalla.get_width() // 2, 230))
        )

        self.pantalla.blit(
            subtitulo,
            subtitulo.get_rect(center=(self.pantalla.get_width() // 2, 290))
        )

        self.botonCargar.center = (
            self.pantalla.get_width() // 2,
            self.pantalla.get_height() // 2
        )

        pygame.draw.rect(
            self.pantalla,
            (45, 110, 170),
            self.botonCargar,
            border_radius=8
        )

        textoBoton = self.fuenteMensaje.render(
            "Load scenario",
            True,
            (255, 255, 255)
        )

        self.pantalla.blit(
            textoBoton,
            textoBoton.get_rect(center=self.botonCargar.center)
        )

        mensaje = self.fuenteMensaje.render(
            self.mensajeEstado,
            True,
            (220, 220, 220)
        )

        self.pantalla.blit(
            mensaje,
            mensaje.get_rect(
                center=(self.pantalla.get_width() // 2, self.pantalla.get_height() - 60)
            )
        )

    def _dibujarMensajeEstado(self):
        mensaje = self.fuenteMensaje.render(
            self.mensajeEstado,
            True,
            (255, 255, 255)
        )

        fondo = pygame.Rect(10, 10, mensaje.get_width() + 20, mensaje.get_height() + 12)

        pygame.draw.rect(self.pantalla, (35, 35, 35), fondo, border_radius=5)
        self.pantalla.blit(mensaje, (20, 16))
