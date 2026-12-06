"""E14. Respaldo complementario con ``pickle``.

Referencias: persistencia02.py y persistencia03.py. Investigación del
estudiante: ``__getstate__``/``__setstate__`` (necesarios porque un
``threading.Lock`` no es serializable).
"""

import pickle
from pathlib import Path

from ..modelo.transaccion import Renta


def respaldar(ruta: str | Path, rentas: list[Renta]) -> int:
    """Serializa una lista de rentas en un archivo binario.

    Args:
        ruta: Ubicación del archivo de respaldo.
        rentas: Lista de rentas que se desea respaldar.

    Returns:
        Número de rentas almacenadas.

    Raises:
        OSError: Si no es posible escribir el archivo.
        pickle.PicklingError: Si falla la serialización.
    """
    # TODO E14: implementar `respaldar`
    with open(ruta, "wb") as archivo:
        pickle.dump(rentas, archivo, protocol=pickle.HIGHEST_PROTOCOL)
    return len(rentas)
    #raise NotImplementedError


def restaurar(ruta: str | Path) -> list[Renta]:
    """Recupera una lista de rentas desde un respaldo.

    Solo deben utilizarse archivos de confianza.

    Args:
        ruta: Ubicación del archivo de respaldo.

    Returns:
        Lista de rentas reconstruidas.

    Raises:
        TypeError: Si el contenido no es una lista de Renta.
        OSError: Si no es posible abrir el archivo.
        pickle.UnpicklingError: Si el respaldo es inválido.
        EOFError: Si el archivo está vacío o incompleto.
    """
    # TODO E14: implementar `restaurar`
    with open(ruta, "rb") as archivo:
        datos: object = pickle.load(archivo)

    if not isinstance(datos, list):
        raise TypeError("El respaldo debe contener una lista de rentas")

    rentas: list[Renta] = []

    for renta in datos:
        if not isinstance(renta, Renta):
            raise TypeError("El respaldo contiene elementos que no son Renta")
        rentas.append(renta)

    return rentas
    #raise NotImplementedError
