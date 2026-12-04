# Defensa_Corredor

**Defensa_Corredor** es una aplicación interactiva desarrollada en Python y Pygame que simula la defensa de un corredor estratégico mediante estructuras de datos y algoritmos sobre grafos.

El jugador debe organizar las defensas de un territorio para detener el avance de un convoy enemigo que intenta atravesar un laberinto desde un punto de entrada hasta una salida. Para conseguirlo, debe planificar la ubicación de torres, administrar recursos, desplegar soldados y aprovechar las conexiones disponibles en el escenario.

## Características principales

- **Representación mediante grafos:** utiliza dos redes independientes: un grafo elevado para la logística y el despliegue defensivo, y un grafo laberinto para el movimiento del convoy.
- **Planeación defensiva:** calcula un árbol de expansión mínima mediante Prim y selecciona posiciones para las torres utilizando una estrategia codiciosa de cobertura.
- **Gestión de unidades:** permite adquirir soldados de distintas especialidades y distribuirlos entre las posiciones defensivas.
- **Transporte terrestre y aéreo:** permite movilizar unidades mediante diferentes medios de transporte y rutas calculadas con algoritmos de caminos mínimos.
- **Convoy dinámico:** calcula sus rutas considerando tanto el tiempo de recorrido como el peligro generado por las defensas.
- **Infraestructura dinámica:** incorpora puentes que pueden destruirse y reconstruirse durante la simulación.
- **Interfaz gráfica:** permite visualizar los escenarios, las unidades, los transportes y el desarrollo de la batalla.

## Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python 3.10+ | Lenguaje principal del proyecto. |
| Pygame | Interfaz gráfica, gestión de eventos y renderizado. |
| Tkinter | Diálogos para seleccionar archivos de escenarios. |
| JSON | Configuración y carga de escenarios. |
| Pytest | Ejecución de pruebas automatizadas. |

Los algoritmos principales sobre grafos se implementaron mediante estructuras propias, sin delegar su funcionamiento a bibliotecas externas especializadas.

## Requisitos

- Windows.
- Python 3.10 o superior.
- pip, para instalar las dependencias.

### Dependencias

La aplicación utiliza **Pygame** como dependencia externa principal.

Los módulos `tkinter`, `json`, `ctypes` y `sys` pertenecen a la biblioteca estándar de Python. No requieren instalación mediante pip.

**Pytest** es una dependencia adicional para ejecutar las pruebas automatizadas del proyecto.

## Instalación

1. Clonar el repositorio:

   ```bash
   git clone <URL_DEL_REPOSITORIO>
   ```

2. Ingresar al directorio del proyecto:

   ```bash
   cd Defensa_Corredor
   ```

3. Crear un entorno virtual:

   ```bash
   python -m venv venv
   ```

4. Activar el entorno virtual:

   ```bash
   venv\Scripts\activate
   ```

5. Instalar Pygame:

   ```bash
   pip install pygame
   ```

6. Instalar Pytest si se desea ejecutar la suite de pruebas:

   ```bash
   pip install pytest
   ```

## Ejecución

Desde el directorio raíz del repositorio, ejecutar:

```bash
python -m src.main
```

Este comando inicia la aplicación gráfica.

## Pruebas

El proyecto incluye pruebas automatizadas para verificar componentes de grafos, algoritmos y servicios.

Para ejecutar la suite de pruebas desde la raíz del repositorio:

```bash
python -m pytest
```

## Documentación

El proyecto cuenta con documentación complementaria:

- **Manual técnico:** describe la arquitectura del software, el modelo de dominio, las estructuras de datos, los algoritmos y los servicios implementados.
- **Manual de usuario:** explica el funcionamiento de la interfaz y las operaciones disponibles.
- **Video tutorial:** demuestra el uso de la aplicación.
- **Video técnico:** presenta la solución y explica sus principales decisiones de implementación.

## Autor

Desarrollado como proyecto académico para la asignatura **Estructuras de Datos** de la Universidad de Caldas.

**Diciembre de 2026.**