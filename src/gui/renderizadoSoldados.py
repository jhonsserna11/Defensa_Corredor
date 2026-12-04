import pygame

from src.domain.Soldado import EspecialidadSoldado, EstadoSoldado
from src.domain.medioTransporte import MedioTransporte

"""Renders soldiers at the base, in transit, and at defensive towers, including their selection states."""
class RenderizadoSoldados:

    COLORES_ESPECIALIDAD = {
        EspecialidadSoldado.INFANTERIA: (65, 145, 220),
        EspecialidadSoldado.FRANCOTIRADOR: (80, 190, 120),
        EspecialidadSoldado.ARTILLERO: (220, 85, 85)
    }

    RADIO_SOLDADO = 9
    SEPARACION = 24

    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.fuente_id = pygame.font.SysFont("Arial", 12, bold=True)

    def dibujar(
        self,
        soldados,
        posicion_base,
        posiciones_vertices,
        operaciones_transporte,
        soldados_seleccionados=None
    ):
        soldados = list(soldados)
        soldados_seleccionados = soldados_seleccionados or set()

        # Soldiers physically present at the base.
        soldados_base = [
            soldado for soldado in soldados
            if soldado.estado in (
                EstadoSoldado.BASE,
                EstadoSoldado.RESERVADO_AEREO
            )
        ]

        posiciones_base_visibles = self.obtener_posiciones(
            soldados_base,
            posicion_base
        )

        for soldado in soldados_base:
            reservado = soldado.estado is EstadoSoldado.RESERVADO_AEREO

            self._dibujar_soldado(
                soldado,
                posiciones_base_visibles[soldado.id],
                soldado.id in soldados_seleccionados,
                reservado
            )

        # Only available soldiers can be selected for another transport.
        posiciones_base = {
            soldado.id: posiciones_base_visibles[soldado.id]
            for soldado in soldados_base
            if soldado.estado is EstadoSoldado.BASE
        }

        # Associate each soldier in transit with its transport operation.
        operaciones_por_soldado = {}

        for operacion in operaciones_transporte.values():
            for soldado in operacion.soldados:
                operaciones_por_soldado[soldado.id] = operacion

        # Soldiers currently travelling between vertices.
        for soldado in soldados:
            if soldado.estado != EstadoSoldado.TRANSITO:
                continue

            operacion = operaciones_por_soldado.get(soldado.id)

            if operacion is None:
                continue

            posicion = self._obtener_posicion_transito(
                operacion,
                soldado,
                posiciones_vertices
            )

            if posicion is not None:
                self._dibujar_soldado(soldado, posicion)

        # Soldiers that have already reached a tower.
        soldados_por_vertice = {}

        for soldado in soldados:
            if soldado.estado != EstadoSoldado.TORRE:
                continue

            vertice = soldado.ubicacion_actual

            if vertice is None or vertice.id not in posiciones_vertices:
                continue

            soldados_por_vertice.setdefault(vertice.id, []).append(soldado)

        for id_vertice, grupo in soldados_por_vertice.items():
            posiciones = self.obtener_posiciones(
                grupo,
                posiciones_vertices[id_vertice]
            )

            for soldado in grupo:
                self._dibujar_soldado(
                    soldado,
                    posiciones[soldado.id]
                )

        # Keep returning only base positions: only those soldiers
        # should remain selectable for a new transport order.
        return posiciones_base

    def _obtener_posicion_transito(
        self,
        operacion,
        soldado,
        posiciones_vertices
    ):
        vertice_actual = operacion.vertice_actual

        if vertice_actual.id not in posiciones_vertices:
            return None

        posicion_origen = posiciones_vertices[vertice_actual.id]

        # If the operation is waiting, the soldier stays at this vertex.
        if operacion.arco_actual is None:
            return posicion_origen

        siguiente = operacion.obtener_siguiente_vertice()

        if siguiente is None or siguiente.id not in posiciones_vertices:
            return posicion_origen

        posicion_destino = posiciones_vertices[siguiente.id]

        if operacion.medio == MedioTransporte.PIE:
            duracion = operacion.arco_actual.tPie
        else:
            duracion = operacion.arco_actual.tMoto

        if duracion <= 0:
            progreso = 1.0
        else:
            progreso = min(
                operacion.tiempo_transcurrido_arco / duracion,
                1.0
            )

        x = posicion_origen[0] + (
            posicion_destino[0] - posicion_origen[0]
        ) * progreso

        y = posicion_origen[1] + (
            posicion_destino[1] - posicion_origen[1]
        ) * progreso

        # Separate soldiers travelling together so they remain visible.
        cantidad = len(operacion.soldados)

        if cantidad > 1:
            indice = next(
                i for i, integrante in enumerate(operacion.soldados)
                if integrante.id == soldado.id
            )
            desplazamiento = (indice - (cantidad - 1) / 2) * 12
            x += desplazamiento

        return int(x), int(y)

    def _dibujar_soldado(self, soldado, posicion, seleccionado=False, reservado=False):
        x, y = posicion

        color = self.COLORES_ESPECIALIDAD.get(
            soldado.especialidad,
            (180, 180, 180)
        )

        pygame.draw.circle(
            self.pantalla,
            color,
            (x, y),
            self.RADIO_SOLDADO
        )

        pygame.draw.circle(
            self.pantalla,
            (255, 255, 255),
            (x, y),
            self.RADIO_SOLDADO,
            2
        )

        if reservado:
            pygame.draw.circle(
                self.pantalla,
                (245, 190, 60),
                (x, y),
                self.RADIO_SOLDADO + 4,
                2
            )

        if seleccionado:
            pygame.draw.circle(
                self.pantalla,
                (53, 201, 230),
                (x, y),
                self.RADIO_SOLDADO + 5,
                2
            )

        etiqueta = self.fuente_id.render(
            str(soldado.id),
            True,
            (255, 255, 255)
        )

        rect_etiqueta = etiqueta.get_rect(center=(x, y))
        self.pantalla.blit(etiqueta, rect_etiqueta)

    def obtener_posiciones(self, soldados, posicion):
        posiciones = {}

        if not soldados:
            return posiciones

        base_x, base_y = posicion
        cantidad_columnas = min(5, len(soldados))

        for indice, soldado in enumerate(soldados):
            columna = indice % cantidad_columnas
            fila = indice // cantidad_columnas

            soldados_en_fila = min(
                cantidad_columnas,
                len(soldados) - fila * cantidad_columnas
            )

            desplazamiento_x = (
                columna - (soldados_en_fila - 1) / 2
            ) * self.SEPARACION

            desplazamiento_y = 32 + fila * self.SEPARACION

            x = int(base_x + desplazamiento_x)
            y = int(base_y + desplazamiento_y)

            posiciones[soldado.id] = (x, y)

        return posiciones