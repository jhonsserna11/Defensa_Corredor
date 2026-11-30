import math

from src.domain.EstadoBatalla import EstadoBatalla
from src.domain.Soldado import EstadoSoldado, EspecialidadSoldado

"""Applies defensive attacks and records combat events."""
def actualizarCombate(estadoActual: EstadoBatalla):
    if not isinstance(estadoActual, EstadoBatalla):
        raise ValueError("El parametro estadoActual debe ser tipo EstadoBatalla")

    convoy = estadoActual.convoy
    maquinas_vivas = [
        maquina for maquina in convoy.maquinas
        if maquina.esta_viva()
    ]

    if not maquinas_vivas:
        return

    posicion_convoy = convoy.obtenerPosicionInterpolada()
    x_convoy, y_convoy = posicion_convoy

    for torre in estadoActual.torres.values():
        x_torre = torre.vertice.posX
        y_torre = torre.vertice.posY

        distancia = math.sqrt(
            (x_convoy - x_torre) ** 2 +
            (y_convoy - y_torre) ** 2
        )

        for soldado in torre.soldados_actuales:
            if soldado.estado is not EstadoSoldado.TORRE:
                continue

            if soldado.torre_asignada is not torre:
                continue

            especialidad = soldado.especialidad

            alcance = especialidad.alcance_base * (
                1 + estadoActual.beta * torre.altura
            )

            if distancia > alcance:
                continue

            intervalo = 1 / especialidad.frecuencia

            if soldado.ultimo_ataque is None:
                _ejecutarAtaque(
                    estadoActual,
                    soldado,
                    posicion_convoy
                )
                soldado.registrar_ataque(estadoActual.tiempo)
                continue

            while (
                estadoActual.tiempo - soldado.ultimo_ataque
                >= intervalo - 1e-9
            ):
                instante = soldado.ultimo_ataque + intervalo

                _ejecutarAtaque(
                    estadoActual,
                    soldado,
                    posicion_convoy,
                    instante
                )

                soldado.registrar_ataque(instante)

                if not any(
                    maquina.esta_viva()
                    for maquina in convoy.maquinas
                ):
                    return


def _ejecutarAtaque(
    estadoActual: EstadoBatalla,
    soldado,
    posicion_convoy,
    instante=None
):
    maquinas_vivas = [
        maquina for maquina in estadoActual.convoy.maquinas
        if maquina.esta_viva()
    ]

    if not maquinas_vivas:
        return

    especialidad = soldado.especialidad
    danio = especialidad.danio

    if especialidad is EspecialidadSoldado.ARTILLERO:
        objetivos = maquinas_vivas
    else:
        objetivo = min(
            maquinas_vivas,
            key=lambda maquina: (
                maquina.vida_actual,
                maquina.id
            )
        )
        objetivos = [objetivo]

    impactos = []
    eliminaciones = []

    for maquina in objetivos:
        vida_anterior = maquina.vida_actual

        maquina.recibirDanio(danio)

        danio_aplicado = vida_anterior - maquina.vida_actual

        impactos.append({
            "maquina_id": maquina.id,
            "tipo_maquina": maquina.tipo.name,
            "danio": danio_aplicado,
            "vida_restante": maquina.vida_actual
        })

        if not maquina.esta_viva():
            recompensa = maquina.tipo.recompensa

            estadoActual.presupuesto.ingresar(recompensa)

            eliminaciones.append({
                "maquina_id": maquina.id,
                "tipo_maquina": maquina.tipo.name,
                "recompensa": recompensa
            })

    torre = soldado.torre_asignada

    estadoActual.registrarEventoCombate({
        "tipo": "ATAQUE",
        "soldado_id": soldado.id,
        "especialidad": especialidad.name,
        "origen": (
            torre.vertice.posX,
            torre.vertice.posY
        ),
        "destino": posicion_convoy,
        "impactos": impactos,
        "eliminaciones": eliminaciones,
        "instante": (
            estadoActual.tiempo
            if instante is None
            else instante
        )
    })
