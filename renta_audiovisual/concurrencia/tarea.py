"""E12. Tarea periódica con detención cooperativa.

Referencias: thread07.py (subclase de ``threading.Thread`` con ``run``),
thread04.py (``threading.Event``), thread01.py (``join``).
"""

import threading
from abc import ABC, abstractmethod


class TareaPeriodica(threading.Thread, ABC):
    """Hilo que ejecuta ``ejecutar()`` cada ``periodo`` segundos hasta ``detener()``."""

    def __init__(self, periodo: float, nombre: str = "tarea") -> None:
        """Inicializa el hilo, su periodo y el evento de detención.

        Args:
            periodo: Intervalo en segundos entre ejecuciones.
            nombre: Nombre identificador del hilo.

        Raises:
            ValueError: Si el periodo no es positivo.
        """
        # TODO E12: implementar `TareaPeriodica.__init__`
        super().__init__(name=nombre, daemon=False)

        if periodo <= 0:
            raise ValueError("El periodo debe ser positivo.")

        self._periodo: float = periodo
        self._alto: threading.Event = threading.Event()
        self.ejecuciones: int = 0
        #raise NotImplementedError

    def run(self) -> None:
        """Ejecuta periódicamente la tarea hasta recibir la señal de detención.

        Incrementa el contador después de cada ejecución completada
        y realiza una espera interrumpible mediante el evento.
        """
        # TODO E12: implementar `TareaPeriodica.run`
        while not self._alto.is_set():
            self.ejecutar()
            self.ejecuciones += 1
            self._alto.wait(self._periodo)
        #raise NotImplementedError

    def detener(self, espera: float = 2.0) -> None:
        """Solicita la detención cooperativa del hilo.

        Activa el evento de detención y espera la finalización
        del hilo durante el tiempo indicado.

        Args:
            espera: Tiempo máximo de espera en segundos.
        """
        # TODO E12: implementar `TareaPeriodica.detener`
        self._alto.set()

        if self.is_alive() and threading.current_thread() is not self:
            self.join(timeout=espera)
        #raise NotImplementedError

    @abstractmethod
    def ejecutar(self) -> None:
        """Trabajo de cada ciclo."""
