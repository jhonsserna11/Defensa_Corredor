
import pygame
from src.domain.Soldado import EspecialidadSoldado


"""Renders and manages the soldier purchase interface."""
class RenderizadoCompra:
    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.abierto = False

        self.especialidad_seleccionada = EspecialidadSoldado.INFANTERIA
        self.cantidad = 1

        self.botones_especialidad = {}
        self.boton_menos = pygame.Rect(0, 0, 35, 35)
        self.boton_mas = pygame.Rect(0, 0, 35, 35)
        self.boton_confirmar = pygame.Rect(0, 0, 130, 40)
        self.boton_cancelar = pygame.Rect(0, 0, 100, 40)

        self.fuente = pygame.font.SysFont("Arial", 24, bold=True)
        self.fuente_secundaria = pygame.font.SysFont("Arial", 17)

    
    def dibujar(self):
        if not self.abierto:
            return

        ancho, alto = self.pantalla.get_size()

        overlay = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        self.pantalla.blit(overlay, (0, 0))

        panel = pygame.Rect(0, 0, 460, 410)
        panel.center = (ancho // 2, alto // 2)

        pygame.draw.rect(self.pantalla, (35, 40, 50), panel, border_radius=12)
        pygame.draw.rect(self.pantalla, (75, 145, 210), panel, 2, border_radius=12)

        titulo = self.fuente.render("Comprar soldados", True, (255, 255, 255))
        self.pantalla.blit(titulo, (panel.x + 25, panel.y + 20))

        self.botones_especialidad = {}

        for i, especialidad in enumerate(EspecialidadSoldado):
            rect = pygame.Rect(panel.x + 25, panel.y + 80 + i * 55, 410, 42)
            self.botones_especialidad[especialidad] = rect

            seleccionada = especialidad == self.especialidad_seleccionada
            color = (55, 100, 145) if seleccionada else (55, 60, 72)

            pygame.draw.rect(self.pantalla, color, rect, border_radius=6)

            texto = f"{especialidad.name.capitalize()} - ${especialidad.costo}"
            superficie = self.fuente_secundaria.render(texto, True, (255, 255, 255))
            self.pantalla.blit(superficie, superficie.get_rect(center=rect.center))

        self.boton_menos = pygame.Rect(panel.centerx - 85, panel.y + 260, 35, 35)
        self.boton_mas = pygame.Rect(panel.centerx + 50, panel.y + 260, 35, 35)

        for rect, simbolo in ((self.boton_menos, "-"), (self.boton_mas, "+")):
            pygame.draw.rect(self.pantalla, (65, 75, 90), rect, border_radius=5)
            texto = self.fuente.render(simbolo, True, (255, 255, 255))
            self.pantalla.blit(texto, texto.get_rect(center=rect.center))

        cantidad = self.fuente_secundaria.render(
            str(self.cantidad), True, (255, 255, 255)
        )
        self.pantalla.blit(cantidad, cantidad.get_rect(center=(panel.centerx, self.boton_mas.centery)))

        costo = self.especialidad_seleccionada.costo * self.cantidad
        texto_costo = self.fuente_secundaria.render(
            f"Costo total: ${costo}", True, (255, 255, 255)
        )
        self.pantalla.blit(texto_costo, texto_costo.get_rect(center=(panel.centerx, panel.y + 325)))

        self.boton_cancelar = pygame.Rect(panel.x + 80, panel.y + 355, 100, 40)
        self.boton_confirmar = pygame.Rect(panel.x + 260, panel.y + 355, 130, 40)

        for rect, texto, color in (
            (self.boton_cancelar, "Cancelar", (90, 65, 65)),
            (self.boton_confirmar, "Comprar", (45, 125, 80))
        ):
            pygame.draw.rect(self.pantalla, color, rect, border_radius=6)
            superficie = self.fuente_secundaria.render(texto, True, (255, 255, 255))
            self.pantalla.blit(superficie, superficie.get_rect(center=rect.center))

    def procesar_click(self, posicion):
        if not self.abierto:
            return None

        if self.boton_cancelar.collidepoint(posicion):
            self.abierto = False
            return None

        for especialidad, rect in self.botones_especialidad.items():
            if rect.collidepoint(posicion):
                self.especialidad_seleccionada = especialidad
                return None

        if self.boton_menos.collidepoint(posicion):
            self.cantidad = max(1, self.cantidad - 1)
            return None

        if self.boton_mas.collidepoint(posicion):
            self.cantidad += 1
            return None

        if self.boton_confirmar.collidepoint(posicion):
            return (
                "comprar",
                self.cantidad,
                self.especialidad_seleccionada.name
            )

        return None

