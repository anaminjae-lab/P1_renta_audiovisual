"""E15. Oyentes de eventos (Observer) para desacoplar servicio y UI.

Referencias: jerarquia07.py (interfaz común vía ABC). ``queue.Queue`` es la
única biblioteca adicional (estándar) para pasar eventos entre hilos.
"""

import queue
from abc import ABC, abstractmethod


class Oyente(ABC):
    """Interfaz de quien desea ser notificado."""

    @abstractmethod
    def notificar(self, evento: str, detalle: str) -> None:
        """Recibe un evento (``ALTA``, ``ESTADO``, ``CANCELACION``, ``ALERTA``...)."""


class OyenteMemoria(Oyente):
    """Guarda los eventos en una lista (pruebas y bitácora)."""

    def __init__(self) -> None:
        """Inicializa una lista vacía para almacenar los eventos recibidos."""
        self.eventos: list[tuple[str, str]] = []

    def notificar(self, evento: str, detalle: str) -> None:
        """Almacena el evento y su detalle en la lista de notificaciones."""
        # TODO E15: implementar `OyenteMemoria.notificar`
        self.eventos.append((evento, detalle))
        #raise NotImplementedError


class OyenteCola(Oyente):
    """Deposita eventos en una cola segura; el hilo de la UI la vacía."""

    def __init__(self) -> None:
        """Inicializa una cola segura para comunicar eventos entre hilos."""
        self.cola: queue.Queue[tuple[str, str]] = queue.Queue()

    def notificar(self, evento: str, detalle: str) -> None:
        """Deposita el evento y su detalle en la cola segura entre hilos."""
        # TODO E15: implementar `OyenteCola.notificar`
        self.cola.put((evento, detalle))
        #raise NotImplementedError

    def pendientes(self) -> list[tuple[str, str]]:
        """Extrae sin bloquear todos los eventos pendientes.

        Devuelve los eventos en orden de llegada y los elimina
        de la cola. Si no existen eventos, devuelve una lista vacía.
        """
        # TODO E15: implementar `OyenteCola.pendientes`
        eventos: list[tuple[str, str]] = []

        while True:
            try:
                eventos.append(self.cola.get_nowait())
            except queue.Empty:
                return eventos
        #raise NotImplementedError
