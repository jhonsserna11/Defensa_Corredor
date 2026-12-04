import pygame
import ctypes
import tkinter as tk
from tkinter import filedialog

from src.controllers.escenario_controlador import escenario_controlador
from src.controllers.Simulacion_controlador import SimulacionControlador
from src.gui.renderizado import Renderizado
from src.domain.medioTransporte import MedioTransporte

"""Runs the Pygame application, manages user input, and coordinates scenario loading and simulation rendering."""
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
        self.escenario = None
        self.controlador = None
        self.renderizado = None

        self.torreDestinoPendiente = None

        # Interface elements
        self.fuente = pygame.font.SysFont("Arial", 28)
        self.fuenteMensaje = pygame.font.SysFont("Arial", 20)

        self.botonCargar = pygame.Rect(0, 0, 260, 65)
        self.mensajeEstado = "Para seleccionar archivo JSON puede dar click en la tecla L."

        self.modal = None
        self.botonModal = None

        self.resultadoMostrado = False

        self.fuenteModalTitulo = pygame.font.SysFont("Arial", 25, bold=True)
        self.fuenteModalMensaje = pygame.font.SysFont("Arial", 18)
        self.fuenteModalBoton = pygame.font.SysFont("Arial", 17, bold=True)

    def ejecutar(self):
        while self.ejecutando:
            dt = self.reloj.tick(self.FPS) / 1000.0

            self._procesar_eventos()

            if self.controlador is not None:
                self.controlador.actualizar(dt)

                if self.renderizado.estadoBatalla is not None:
                    estado = self.renderizado.estadoBatalla

                    eventos = estado.consumirEventosCombate()
                    self.renderizado.actualizarCombate(dt, eventos)

                    if (
                        estado.estado in ("VICTORIA", "DERROTA")
                        and not self.resultadoMostrado
                    ):
                        if estado.estado == "VICTORIA":
                            self.modal = {
                                "titulo": "¡Victoria!",
                                "mensaje": "Todas las maquinas enemigas han sido eliminadas.",
                                "tipo": "exito"
                            }
                        else:
                            self.modal = {
                                "titulo": "¡Derrota!",
                                "mensaje": "Una maquina enemiga ha alcanzado la salida.",
                                "tipo": "error"
                            }

                        self.resultadoMostrado = True

                self.renderizado.dibujar()
            else:
                self._dibujarPantallaInicial()

            self._dibujarModal()
            pygame.display.flip()

        pygame.quit()

    def _procesar_eventos(self):
        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                self.ejecutando = False

            elif evento.type == pygame.VIDEORESIZE:
                self.pantalla = pygame.display.get_surface()

                if self.renderizado is not None:
                    self.renderizado.pantalla = self.pantalla

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:

                    if self.modal is not None:
                        if (
                            self.botonModal is not None
                            and self.botonModal.collidepoint(evento.pos)
                        ):
                            self.modal = None
                        continue

                    if self.renderizado is not None:
                        accion = self.renderizado.procesar_click(evento.pos)

                        if accion == "calcular_planificacion":
                            self.controlador.calcularPlanificacion()

                            self.renderizado.actualizarPlanificacion(
                                self.controlador.arbolMinimo,
                                self.controlador.torresElegidas,
                                self.controlador.corredoresCubiertos
                            )

                        elif accion == "iniciar_batalla":
                            try:
                                self.controlador.iniciarBatalla()

                                self.renderizado.actualizarEstadoBatalla(
                                    self.controlador.estadoBatalla
                                )

                                self.modal = {
                                    "titulo": "Batalla inicializada",
                                    "mensaje": "La batalla se ha inicializado correctamente.",
                                    "tipo": "exito"
                                }

                            except Exception as error:
                                self.modal = {
                                    "titulo": "Error al iniciar la batalla",
                                    "mensaje": str(error),
                                    "tipo": "error"
                                }

                        elif isinstance(accion, tuple) and accion[0] == "comprar":
                            _, cantidad, especialidad = accion

                            try:
                                soldados = self.controlador.comprar(cantidad, especialidad)

                                self.renderizado.renderizadoCompra.abierto = False

                                self.modal = {
                                    "titulo": "Compra realizada",
                                    "mensaje": f"Se compraron {len(soldados)} soldados correctamente.",
                                    "tipo": "exito"
                                }

                            except Exception as error:
                                self.modal = {
                                    "titulo": "Error en la compra",
                                    "mensaje": str(error),
                                    "tipo": "error"
                                }

                        elif (isinstance(accion, tuple) and accion[0] == "seleccionar_helicoptero"):
                            self.renderizado.helicopteroSeleccionado = accion[1]

                        elif isinstance(accion, tuple) and accion[0] == "seleccionar_torre":
                            if self.renderizado.modoTransporteAereo:
                                try:
                                    ids_soldados = list(
                                        self.renderizado.soldadosSeleccionados
                                    )

                                    id_helicoptero = (
                                        self.renderizado.helicopteroSeleccionado
                                    )

                                    self.controlador.ordenarTransporteAereo(
                                        ids_soldados,
                                        accion[1],
                                        id_helicoptero
                                    )

                                    self.modal = {
                                        "titulo": "Transporte aéreo ordenado",
                                        "mensaje": (
                                            "El helicóptero comenzó la operación."
                                        ),
                                        "tipo": "exito"
                                    }

                                    self.renderizado.soldadosSeleccionados.clear()
                                    self.renderizado.torreSeleccionada = None
                                    self.renderizado.helicopteroSeleccionado = None
                                    self.renderizado.modoTransporteAereo = False

                                except Exception as error:
                                    self.modal = {
                                        "titulo": "Error en el transporte aéreo",
                                        "mensaje": str(error),
                                        "tipo": "error"
                                    }

                            else:
                                self.torreDestinoPendiente = accion[1]

                                self.modal = {
                                    "titulo": "Medio de transporte:",
                                    "mensaje": (
                                        "tecla P -> A pie\n\n--------------------"
                                        "tecla M -> Motocicleta\n\n----------"
                                        "Presiona ESC para cancelar."
                                    ),
                                    "tipo": "info"
                                }
                    if self.renderizado is None and self.botonCargar.collidepoint(evento.pos):
                        self._seleccionarEscenario()

            elif evento.type == pygame.KEYDOWN:
                if self.torreDestinoPendiente is not None:

                    if evento.key == pygame.K_ESCAPE:
                        self.torreDestinoPendiente = None
                        self.modal = None

                    elif evento.key in (pygame.K_p, pygame.K_m):

                        medio = (
                            MedioTransporte.PIE
                            if evento.key == pygame.K_p
                            else MedioTransporte.MOTOCICLETA
                        )

                        try:
                            ids_soldados = list(
                                self.renderizado.soldadosSeleccionados
                            )

                            operacion = self.controlador.ordenarTransporte(
                                ids_soldados,
                                self.torreDestinoPendiente,
                                medio
                            )

                            self.renderizado.soldadosSeleccionados.clear()
                            self.renderizado.torreSeleccionada = None

                            self.modal = {
                                "titulo": "Transporte ordenado",
                                "mensaje": "Los soldados comenzaron su desplazamiento.",
                                "tipo": "exito"
                            }

                        except Exception as error:
                            self.modal = {
                                "titulo": "Error al ordenar el transporte",
                                "mensaje": str(error),
                                "tipo": "error"
                            }

                        self.torreDestinoPendiente = None

                    continue
                if self.modal is not None:
                    if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                        self.modal = None
                    continue

                if self.renderizado is not None:
                    accion = self.renderizado.procesar_tecla_info(evento)
                    if isinstance(accion, tuple) and accion[0] == "configuracion_actualizada":
                        if accion[1]:
                            self.controlador.planificacionRealizada = False
                            self.controlador.arbolMinimo = None
                            self.controlador.torresElegidas = None
                            self.controlador.corredoresCubiertos = None
                            self.renderizado.actualizarPlanificacion(None, None, None)
                
                if evento.key == pygame.K_l:
                    self._seleccionarEscenario()
            elif evento.type == pygame.TEXTINPUT:
                if self.renderizado is not None:
                    self.renderizado.procesar_texto_info(evento.text)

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
            nuevoControlador = SimulacionControlador(escenario)

            nuevoRenderizado = Renderizado(self.pantalla, escenario.grafoElevado, escenario.grafoLaberinto, escenario)

            # Update the application only after successful construction
            self.escenario = escenario
            self.controlador = nuevoControlador
            self.renderizado = nuevoRenderizado
            self.resultadoMostrado = False

            self.modal = {
                "titulo": "Escenario cargado",
                "mensaje": "El escenario se ha cargado correctamente.",
                "tipo": "exito"
            }

        except Exception as error:
            self.modal = {
                "titulo": "Error al cargar el escenario",
                "mensaje": str(error),
                "tipo": "error"
            }

    def _dibujarPantallaInicial(self):
        self.pantalla.fill((25, 30, 40))

        titulo = self.fuente.render(
            "La derrota del dictador General P. Tardo",
            True,
            (255, 255, 255)
        )

        subtitulo = self.fuenteMensaje.render(
            "Selecciona un Escenario JSON para iniciar.",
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
            "Cargar Archivo",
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

    def _dibujarModal(self):
        if self.modal is None:
            return

        ancho, alto = self.pantalla.get_size()

        # Draw a translucent overlay over the application.
        superposicion = pygame.Surface(
            (ancho, alto),
            pygame.SRCALPHA
        )
        superposicion.fill((0, 0, 0, 165))
        self.pantalla.blit(superposicion, (0, 0))

        # Define the modal window.
        ancho_modal = min(560, ancho - 40)
        alto_modal = 230

        ventana = pygame.Rect(
            0, 0,
            ancho_modal,
            alto_modal
        )
        ventana.center = (ancho // 2, alto // 2)

        color_acento = (
            (75, 190, 125)
            if self.modal["tipo"] == "exito"
            else (220, 85, 85)
        )

        pygame.draw.rect(
            self.pantalla,
            (34, 39, 50),
            ventana,
            border_radius=12
        )

        pygame.draw.rect(
            self.pantalla,
            color_acento,
            ventana,
            2,
            border_radius=12
        )

        # Draw the title.
        titulo = self.fuenteModalTitulo.render(
            self.modal["titulo"],
            True,
            color_acento
        )

        rect_titulo = titulo.get_rect(
            center=(ventana.centerx, ventana.y + 45)
        )

        self.pantalla.blit(titulo, rect_titulo)

        # Wrap the message to fit inside the modal.
        palabras = self.modal["mensaje"].split()
        lineas = []
        linea_actual = ""

        ancho_texto = ancho_modal - 70

        for palabra in palabras:
            prueba = f"{linea_actual} {palabra}".strip()

            if self.fuenteModalMensaje.size(prueba)[0] <= ancho_texto:
                linea_actual = prueba
            else:
                if linea_actual:
                    lineas.append(linea_actual)
                linea_actual = palabra

        if linea_actual:
            lineas.append(linea_actual)

        # Draw the message lines.
        for i, linea in enumerate(lineas):
            texto = self.fuenteModalMensaje.render(
                linea,
                True,
                (220, 220, 220)
            )

            rect_texto = texto.get_rect(
                center=(
                    ventana.centerx,
                    ventana.y + 105 + i * 25
                )
            )

            self.pantalla.blit(texto, rect_texto)

        # Draw the confirmation button.
        self.botonModal = pygame.Rect(
            0, 0,
            130, 40
        )
        self.botonModal.center = (
            ventana.centerx,
            ventana.bottom - 35
        )

        pygame.draw.rect(
            self.pantalla,
            color_acento,
            self.botonModal,
            border_radius=7
        )

        texto_boton = self.fuenteModalBoton.render(
            "Aceptar",
            True,
            (255, 255, 255)
        )

        rect_boton = texto_boton.get_rect(
            center=self.botonModal.center
        )

        self.pantalla.blit(texto_boton, rect_boton)