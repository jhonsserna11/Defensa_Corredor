
from src.gui.pygame_app import PygameApp
from src.controllers.Simulacion_controlador import SimulacionControlador

from src.scenarios.escenario_prueba import crear_escenario_prueba

def main():

    grafoElevado, grafoLaberinto = crear_escenario_prueba()

    controlador = SimulacionControlador(
        grafoElevado,
        grafoLaberinto
    )

    aplicacion = PygameApp(controlador)
    aplicacion.ejecutar()

if __name__ == "__main__":
    main()
