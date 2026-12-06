"""E02. Contrato raíz del dominio Renta de equipo audiovisual.

Abstracción (Booch): define QUÉ se puede pedir a todo objeto cotizable,
sin decir CÓMO. Referencias: jerarquia06.py (ABC y @abstractmethod),
construccion09.py (@classmethod y @staticmethod), construccion01.py
(atributos de clase).
"""

from abc import ABC, abstractmethod
from typing import ClassVar


class Tarifable(ABC):
    """Contrato raíz de los objetos que pueden cotizarse por días.

    Define una clase base abstracta que establece las operaciones
    comunes de cotización y delega el cálculo a los subtipos
    mediante el método abstracto _calcular().

    Attributes:
        MONEDA: Código de la moneda utilizada en las cotizaciones.
        IVA: Tasa del impuesto al valor agregado.
    """

    MONEDA: ClassVar[str] = "MXN"
    IVA: ClassVar[float] = 0.16

    def cotizar(self, dias: int) -> float:
        """Calcula la cotización mediante el método plantilla.

        Valida la cantidad de días y delega el cálculo al método
        _calcular(), implementado por cada subtipo.

        Args:
            dias: Número de días de renta.

        Returns:
            Importe de la cotización sin IVA.

        Raises:
            ValueError: Si los días de renta son menores que 1.
        """
        if dias <1:
            raise ValueError("Los dias de renta deben ser al menos 1")
        return self._calcular(dias)
        # TODO E02: implementar `Tarifable.cotizar`
        #raise NotImplementedError

    def cotizar_con_iva(self, dias: int) -> float:
        """Calcula la cotización incluyendo el IVA.

        Obtiene la cotización base, aplica la tasa de IVA y
        redondea el resultado a dos decimales.

        Args:
            dias: Número de días de renta.

        Returns:
            Importe de la cotización con IVA incluido.

        Raises:
            ValueError: Si los días de renta son menores que 1.
        """
        # TODO E02: implementar `Tarifable.cotizar_con_iva`
        subtotal = self.cotizar(dias)
        total = subtotal * (1 + self.IVA)
        return self.redondear(total)
        #raise NotImplementedError

    @abstractmethod
    def _calcular(self, dias: int) -> float:
        """Define el paso variable del método plantilla.

        Cada subtipo debe implementar su propia lógica de cálculo
        de acuerdo con sus características y reglas de cotización.

        Args:
            dias: Número de días de renta.

        Returns:
            Importe de la cotización calculado por el subtipo.
        """

    @staticmethod
    def redondear(valor: float) -> float:
        """Redondea un valor numérico a dos decimales.

        Es un método estático porque no requiere acceder a los
        atributos de una instancia ni de la clase.

        Args:
            valor: Cantidad numérica que se desea redondear.

        Returns:
            Valor redondeado a dos decimales.
        """
        return round(valor, 2)
        # TODO E02: implementar `Tarifable.redondear`
        #raise NotImplementedError

    @classmethod
    def moneda(cls) -> str:
        """Devuelve la moneda declarada en la clase.

        Utiliza cls para acceder a la constante de clase MONEDA.

        Returns:
            Código de la moneda utilizada en las cotizaciones.
        """
        return cls.MONEDA
        # TODO E02: implementar `Tarifable.moneda`
        #raise NotImplementedError
