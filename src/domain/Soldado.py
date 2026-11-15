import math
from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Protocol


class EspecialidadSoldado(Enum):
    INFANTERIA = "infanteria"
    FRANCOTIRADOR = "francotirador"
    ARTILLERO = "artillero"


class Posicion(Protocol):
    posX: float
    posY: float


class ObjetivoEnemigo(Protocol):
    id: int
    posicion: Posicion
    resisActual: float


@dataclass(frozen=True)
class ResultadoAtaque:
    objetivos: tuple[ObjetivoEnemigo, ...]
    eliminados: tuple[ObjetivoEnemigo, ...]

    @property
    def recompensas_generadas(self) -> int:
        return len(self.eliminados)


class Soldado:
    MAXIMO_POR_TORRE = 3

    _ESTADISTICAS = {
        EspecialidadSoldado.INFANTERIA: (100, 10, 5, 1),
        EspecialidadSoldado.FRANCOTIRADOR: (300, 50, 20, 0.5),
        EspecialidadSoldado.ARTILLERO: (500, 100, 15, 0.2),
    }

    def __init__(self, especialidad: EspecialidadSoldado):
        if not isinstance(especialidad, EspecialidadSoldado):
            raise TypeError("La especialidad debe pertenecer a EspecialidadSoldado")

        self.especialidad = especialidad
        (
            self.costo,
            self.dano,
            self.alcance_base,
            self.frecuencia_ataques,
        ) = self._ESTADISTICAS[especialidad]
        self._llego_a_torre = False
        self._ultimo_ataque: float | None = None

    def llegar_a_torre(self) -> None:
        if not self._llego_a_torre:
            self._llego_a_torre = True
            self._ultimo_ataque = None

    def salir_de_torre(self) -> None:
        self._llego_a_torre = False
        self._ultimo_ataque = None

    def alcance_efectivo(self, beta: float, altura_torre: float) -> float:
        self._validar_no_negativo_finito(beta, "beta")
        self._validar_no_negativo_finito(altura_torre, "La altura de la torre")
        return self.alcance_base * (1 + beta * altura_torre)

    def actualizar_combate(
        self,
        enemigos: Iterable[ObjetivoEnemigo],
        torre: Posicion,
        altura_torre: float,
        beta: float,
        instante: float,
    ) -> ResultadoAtaque | None:
        if not self._llego_a_torre:
            return None

        self._validar_finito(instante, "El instante de combate")
        if self._ultimo_ataque is not None:
            if instante < self._ultimo_ataque:
                raise ValueError("El instante de combate no puede retroceder")
            if instante - self._ultimo_ataque < 1 / self.frecuencia_ataques:
                return None

        alcance = self.alcance_efectivo(beta, altura_torre)
        es_artillero = self.especialidad == EspecialidadSoldado.ARTILLERO
        objetivos: list[ObjetivoEnemigo] = []
        mejor_objetivo: ObjetivoEnemigo | None = None
        ids_enemigos: set[int] = set()
        for enemigo in enemigos:
            self._validar_enemigo(enemigo)
            if enemigo.id in ids_enemigos:
                raise ValueError("Los ids de los enemigos deben ser únicos")
            ids_enemigos.add(enemigo.id)
            if enemigo.resisActual <= 0:
                continue
            if self._esta_en_alcance(enemigo.posicion, torre, alcance):
                if es_artillero:
                    objetivos.append(enemigo)
                elif (
                    mejor_objetivo is None
                    or (enemigo.resisActual, enemigo.id)
                    < (mejor_objetivo.resisActual, mejor_objetivo.id)
                ):
                    mejor_objetivo = enemigo

        if es_artillero:
            if not objetivos:
                return None
        elif mejor_objetivo is not None:
            objetivos = [mejor_objetivo]
        else:
            return None

        eliminados: list[ObjetivoEnemigo] = []
        for enemigo in objetivos:
            enemigo.resisActual = max(0, enemigo.resisActual - self.dano)
            if enemigo.resisActual == 0:
                eliminados.append(enemigo)

        self._ultimo_ataque = instante
        return ResultadoAtaque(tuple(objetivos), tuple(eliminados))

    def esta_en_alcance(
        self,
        posicion: Posicion,
        torre: Posicion,
        altura_torre: float,
        beta: float,
    ) -> bool:
        alcance = self.alcance_efectivo(beta, altura_torre)
        self._validar_posicion(posicion, "La posición objetivo")
        self._validar_posicion(torre, "La posición de la torre")
        return self._esta_en_alcance(posicion, torre, alcance)

    @staticmethod
    def _esta_en_alcance(
        posicion: Posicion,
        torre: Posicion,
        alcance: float,
    ) -> bool:
        return math.hypot(
            posicion.posX - torre.posX,
            posicion.posY - torre.posY,
        ) <= alcance

    @classmethod
    def _validar_enemigo(cls, enemigo: ObjetivoEnemigo) -> None:
        if not isinstance(enemigo.id, int) or isinstance(enemigo.id, bool):
            raise TypeError("El id del enemigo debe ser entero")
        cls._validar_finito(enemigo.resisActual, "La resistencia del enemigo")
        cls._validar_posicion(enemigo.posicion, "La posición del enemigo")

    @staticmethod
    def _validar_posicion(posicion: Posicion, nombre: str) -> None:
        for coordenada in ("posX", "posY"):
            valor = getattr(posicion, coordenada)
            if not isinstance(valor, (int, float)) or isinstance(valor, bool):
                raise TypeError(f"{nombre}: {coordenada} debe ser numerica")
            if not math.isfinite(valor):
                raise ValueError(f"{nombre}: {coordenada} debe ser finita")

    @staticmethod
    def _validar_finito(valor: float, nombre: str) -> None:
        if not isinstance(valor, (int, float)) or isinstance(valor, bool):
            raise TypeError(f"{nombre} debe ser numerico")
        if not math.isfinite(valor):
            raise ValueError(f"{nombre} debe ser finito")

    @classmethod
    def _validar_no_negativo_finito(cls, valor: float, nombre: str) -> None:
        cls._validar_finito(valor, nombre)
        if valor < 0:
            raise ValueError(f"{nombre} no puede ser negativo")
