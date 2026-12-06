"""Renta de equipo audiovisual — miniproyecto de Tecnologías de Programación (TecNM, IT Orizaba).

Paquetes: modelo, funcional, eventos, concurrencia, persistencia, servicio, app, ui.
Dependencias permitidas: ui → app → servicio → {modelo, funcional, eventos,
concurrencia, persistencia}; persistencia → modelo; modelo no depende de nadie.

Attributes:
    PROYECTO: Nombre oficial del proyecto.
"""

#: Nombre oficial del proyecto.
PROYECTO = "Renta de equipo audiovisual"


def info() -> dict[str, str]:
    """Devuelve los metadatos generales del proyecto.

    Proporciona información para la interfaz de usuario y el README.

    Returns:
        Diccionario con el nombre del proyecto, la versión,
        la versión de Python y la tecnología de interfaz.
    """
    # TODO E01: implementar `info`
    return {
        "nombre": PROYECTO,
        "version": "0.1.0",
        "python": "3.13",
        "interfaz": "Tkinter + ttk"
    }
