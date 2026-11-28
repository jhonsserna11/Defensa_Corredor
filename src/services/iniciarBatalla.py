from src.domain.EstadoBatalla import EstadoBatalla
from src.domain.Torre import Torre
from src.domain.Maquina import Maquina, TipoMaquina
from src.domain.Convoy import Convoy
from src.domain.Helicoptero import Helicoptero
from src.domain.Presupuesto import Presupuesto


"""Initializes the runtime entities and state of a battle."""
def iniciarBatalla(escenario, torresElegidas):
    # Initialize defensive towers.
    torres = {}

    for idVertice in torresElegidas:
        vertice = escenario.grafoElevado.obtenerVertice(idVertice)
        altura = escenario.alturasTorres[idVertice]
        torre = Torre(vertice, altura)
        torres[idVertice] = torre

    # Initialize enemy machines.
    maquinas = []
    idMaquina = 1

    tiposMaquina = {
        "tanques": TipoMaquina.TANQUE,
        "camiones": TipoMaquina.CAMION,
        "soldadosRobot": TipoMaquina.SOLDADO
    }

    for nombreTipo, tipo in tiposMaquina.items():
        cantidad = escenario.unidadesEnemigas[nombreTipo]

        for _ in range(cantidad):
            maquina = Maquina(idMaquina, tipo)
            maquinas.append(maquina)
            idMaquina += 1

    # Initialize the enemy convoy.
    verticeEntrada = escenario.grafoLaberinto.obtenerVertice(
        escenario.idEntrada
    )

    convoy = Convoy(maquinas, verticeEntrada)

    # Initialize helicopters.
    helicopteros = {}

    for datos in escenario.helicopteros:
        ubicacion = escenario.grafoElevado.obtenerVertice(
            datos["posicionInicial"]
        )

        helicoptero = Helicoptero(
            datos["id"],
            datos["velocidad"],
            datos["costo"],
            datos["usosMaximos"],
            ubicacion
        )

        helicopteros[helicoptero.id] = helicoptero

    # Initialize the battle budget.
    presupuesto = Presupuesto(escenario.presupuestoInicial)

    # Create the initial battle state.
    return EstadoBatalla(
        torres=torres,
        soldados={},
        convoy=convoy,
        helicopteros=helicopteros,
        presupuesto=presupuesto,
        alpha = escenario.alpha,
        beta = escenario.beta
    )
