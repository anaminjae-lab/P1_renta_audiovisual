"""E07–E08 y E14. Transacción con estados, composición de líneas y totales.

Referencias: demo.py y jerarquia13.py (clase anidada), construccion13.py
(la parte la crea el todo), thread07.py (sección crítica), persistencia03.py
(pickle de objetos).
"""

import threading
from datetime import date
from typing import ClassVar

from .actor import Productora
from .clave import Clave
from .contrato import Tarifable
from .elemento import Equipo


class Renta:
    """Transacción del dominio: renta de uno o más equipos."""

    PREFIJO: ClassVar[str] = "REN"
    ABIERTA: ClassVar[str] = "ABIERTA"
    EN_CURSO: ClassVar[str] = "EN_CURSO"
    CERRADA: ClassVar[str] = "CERRADA"
    CANCELADA: ClassVar[str] = "CANCELADA"
    # TODO E07: traducir el diagrama de estados (§6) a una tabla de transiciones
    TRANSICIONES: ClassVar[dict[str, tuple[str, ...]]]={
        ABIERTA: (EN_CURSO, CANCELADA),
        EN_CURSO: (CERRADA, CANCELADA),
        CERRADA:(),
        CANCELADA:(),
    }
    """Relaciona cada estado con sus posibles estados de destino.

        Las tuplas vacías representan estados terminales que no
        permiten nuevas transiciones.
        """

    class Linea:
        """Parte de la composición: sólo existe dentro de su transacción."""

        def __init__(self, contenedora: "Renta", equipo: Equipo, dias: int) -> None:
            """Inicializa una línea asociada a su renta contenedora.

            Args:
                contenedora: Renta propietaria de la línea.
                equipo: Equipo audiovisual que se renta.
                dias: Cantidad de días de renta.

            Raises:
                ValueError: Si los días no son un entero mayor o igual a uno.
            """
            # TODO E07: implementar `Renta.Linea.__init__`
            if type(dias) is not int or dias < 1:
                raise ValueError("Los dias deben ser un entero mayor o igual a 1")

            self.__contenedora = contenedora
            self.__equipo = equipo
            self.__dias = dias
            #raise NotImplementedError

        @property
        def contenedora(self) -> "Renta":
            """Devuelve la renta propietaria de esta línea.

            Returns:
                Referencia a la instancia de Renta que contiene la línea.
            """
            # TODO E07: implementar `Renta.Linea.contenedora`
            return self.__contenedora
            #raise NotImplementedError

        @property
        def equipo(self) -> Equipo:
            """Devuelve el equipo audiovisual asociado a la línea.

            Returns:
                Referencia al equipo que se renta.
            """
            # TODO E07: implementar `Renta.Linea.equipo`
            return self.__equipo
            #raise NotImplementedError

        @property
        def dias(self) -> int:
            """Devuelve la cantidad de días de renta de la línea.

            Returns:
                Número entero de días, mayor o igual a uno.
            """
            # TODO E07: implementar `Renta.Linea.dias`
            return self.__dias
            #raise NotImplementedError

        def importe(self) -> float:
            """Calcula el importe de la línea mediante la cotización
                polimórfica del equipo por los días de renta.

            Returns:
                Importe de la línea en MXN, sin IVA y antes de aplicar
                el descuento de la productora.
            """
            # TODO E08: implementar `Renta.Linea.importe`
            return self.equipo.cotizar(self.dias)
            #raise NotImplementedError

    def __init__(
        self,
        productora: Productora,
        fecha: date,
        clave: str | None = None,
        estado: str = "ABIERTA",
        alertada: bool = False,
    ) -> None:
        """Inicializa una renta nueva o recuperada de persistencia.

        Args:
            productora: Productora asociada a la renta.
            fecha: Fecha de apertura.
            clave: Clave existente o None para generar una nueva.
            estado: Estado inicial o recuperado de la renta.
            alertada: Indica si el monitor ya emitió una alerta.

        Raises:
            ValueError: Si la clave o el estado son inválidos.
        """

        # TODO E07: implementar `Renta.__init__`
        if estado not in self.TRANSICIONES:
            raise ValueError("Estado de renta no valido")

        if clave is None:
            self.__clave = Clave.siguiente(self.PREFIJO)
        else:
            if not Clave.es_valida(clave) or clave[:3] != self.PREFIJO:
                raise ValueError("Clave de renta no valido")

            Clave.registrar(clave)
            self.__clave = clave
        self.__productora = productora
        self.__fecha = fecha
        self.__estado = estado
        self.__lineas: list[Renta.Linea] = []
        self._candado = threading.Lock()
        self.alertada = alertada
        #raise NotImplementedError

    @property
    def clave(self) -> str:
        """Devuelve la clave identificadora de la renta.

        Returns:
            Clave de la renta con prefijo REN.
        """
        # TODO E07: implementar `Renta.clave`
        return self.__clave
        #raise NotImplementedError

    @property
    def productora(self) -> Productora:
        """Devuelve la productora asociada a la renta.

        Returns:
            Referencia a la instancia de Productora asociada.
        """
        # TODO E07: implementar `Renta.productora`
        return self.__productora
        #raise NotImplementedError

    @property
    def fecha(self) -> date:
        """Devuelve la fecha de apertura de la renta.

        Returns:
            Objeto date que representa la fecha de apertura.
        """
        # TODO E07: implementar `Renta.fecha`
        return self.__fecha
        #raise NotImplementedError

    @property
    def estado(self) -> str:
        """Devuelve el estado actual de la renta.

        Returns:
            Estado actual: ABIERTA, EN_CURSO, CERRADA o CANCELADA.
        """
        # TODO E07: implementar `Renta.estado`
        return self.__estado
        #raise NotImplementedError

    @property
    def lineas(self) -> tuple["Renta.Linea", ...]:
        """Devuelve una vista inmutable de las líneas de la renta.

        Returns:
            Tupla con las líneas que pertenecen a la renta.
        """
        # TODO E07: implementar `Renta.lineas`
        return tuple(self.__lineas)
        #raise NotImplementedError

    def agregar(self, equipo: Equipo, dias: int) -> "Renta.Linea":
        """Crea y agrega una línea a la renta de forma sincronizada.

        Args:
            equipo: Equipo audiovisual que se desea rentar.
            dias: Cantidad de días de renta.

        Returns:
            Línea creada y asociada a esta renta.

        Raises:
            ValueError: Si la renta no está abierta o los días
                no son un entero mayor o igual a uno.
        """
        # TODO E07: implementar `Renta.agregar`
        with self._candado:
            if self.__estado != self.ABIERTA:
                raise ValueError("La renta debe estar abierta")
            linea = self.Linea(self, equipo, dias)
            self.__lineas.append(linea)
            return linea
        #raise NotImplementedError

    # EXT.04: modificación de la productora de una renta.
    def cambiar_productora(self, productora: Productora) -> None:
        """Cambia la productora de una renta abierta.

        Args:
            productora: Nueva productora asociada a la renta.

        Raises:
            ValueError: Si la renta no está abierta.
        """
        with self._candado:
            if self.__estado != self.ABIERTA:
                raise ValueError("La renta debe estar abierta")

            self.__productora = productora

    # EXT.05: modificación de una línea de renta.
    def modificar_linea(
        self,
        indice: int,
        equipo: Equipo,
        dias: int,
    ) -> None:
        """Modifica una línea perteneciente a una renta abierta.

        Args:
            indice: Posición de la línea dentro de la renta.
            equipo: Nuevo equipo asociado a la línea.
            dias: Nueva cantidad de días de renta.

        Raises:
            ValueError: Si la renta no está abierta, el índice
                es inválido o los días no son válidos.
        """
        with self._candado:
            if self.__estado != self.ABIERTA:
                raise ValueError("La renta debe estar abierta")

            if not 0 <= indice < len(self.__lineas):
                raise ValueError("Indice de linea invalido")

            nueva = self.Linea(self, equipo, dias)
            self.__lineas[indice] = nueva

    # EXT.05: eliminación de una línea de renta.
    def eliminar_linea(self, indice: int) -> None:
        """Elimina una línea perteneciente a una renta abierta.

        Args:
            indice: Posición de la línea que se desea eliminar.

        Raises:
            ValueError: Si la renta no está abierta o el
                índice de la línea es inválido.
        """
        with self._candado:
            if self.__estado != self.ABIERTA:
                raise ValueError("La renta debe estar abierta")

            if not 0 <= indice < len(self.__lineas):
                raise ValueError("Indice de linea invalido")

            del self.__lineas[indice]

    def _restaurar_linea(self, equipo: Equipo, dias: int) -> None:
        """Reconstruye una línea durante la recuperación de una renta.

        Agrega la línea sin validar el estado de la renta.
        Su uso está destinado exclusivamente a la persistencia.

        Args:
            equipo: Equipo audiovisual asociado a la línea.
            dias: Cantidad de días de renta.

        Raises:
            ValueError: Si los días no son un entero mayor
                o igual a uno.
        """
        # TODO E07: implementar `Renta._restaurar_linea`
        with self._candado:
            linea = self.Linea(self, equipo, dias)
            self.__lineas.append(linea)
        #raise NotImplementedError

    def cambiar_estado(self, nuevo: str) -> None:
        """Cambia el estado de la renta de forma sincronizada.

        Valida la transición mediante la tabla TRANSICIONES
        y exige al menos una línea para pasar a EN_CURSO.

        Args:
           nuevo: Estado de destino de la renta.

        Raises:
            ValueError: Si la transición no está permitida
                o se intenta pasar a EN_CURSO sin líneas.
        """
        # TODO E07: implementar `Renta.cambiar_estado`
        with self._candado:
            if nuevo not in self.TRANSICIONES[self.__estado]:
                raise ValueError("Transicion de estado no permitida")

            if nuevo == self.EN_CURSO and not self.__lineas:
                raise ValueError("La renta debe tener al menos una linea")

            self.__estado = nuevo
        #raise NotImplementedError

    def antiguedad(self, hoy: date) -> int:
        """Calcula los días transcurridos desde la apertura.

        Args:
            hoy: Fecha de referencia para calcular la antigüedad.

        Returns:
            Número de días entre la apertura y la fecha de referencia.
        """
        # TODO E07: implementar `Renta.antiguedad`
        return (hoy - self.__fecha).days
        #raise NotImplementedError

    def subtotal(self) -> float:
        """Calcula el subtotal de los importes de las líneas
        que pertenecen a la renta.

        Returns:
            Subtotal en MXN redondeado a dos decimales,
            sin IVA y antes de aplicar el descuento.
            Si no existen líneas, devuelve 0.0.
        """
        # TODO E08: implementar `Renta.subtotal`
        return Tarifable.redondear(
            sum((linea.importe() for linea in self.lineas), 0.0)
        )
        #raise NotImplementedError

    def descuento(self) -> float:
        """Calcula el monto del descuento de la renta según
        el nivel de la productora.

        Obtiene el subtotal y aplica la fracción de descuento
        correspondiente al nivel de la productora.

        Returns:
            Monto del descuento en MXN, redondeado a dos
            decimales. Si no existen líneas o el nivel no
            aplica descuento, devuelve 0.0.
        """
        # TODO E08: implementar `Renta.descuento`
        return Tarifable.redondear(
            self.subtotal() * self.productora.descuento()
        )
        #raise NotImplementedError

    def total(self) -> float:
        """Calcula el importe final de la renta después de
        aplicar el descuento correspondiente a la productora.

        Returns:
            Total de la renta en MXN, redondeado a dos
            decimales y sin IVA. Si la renta no contiene
            líneas, devuelve 0.0.
        """
        # TODO E08: implementar `Renta.total`
        return Tarifable.redondear(
            self.subtotal() - self.descuento()
        )
        #raise NotImplementedError

    def __getstate__(self) -> dict[str, object]:
        """Obtiene el estado serializable de la renta.

        Excluye el candado de concurrencia porque no puede
        serializarse mediante pickle. Conserva los demás
        atributos sin modificar la instancia original.

        Returns:
            Diccionario con los atributos serializables
            de la renta.
        """
        # TODO E14: implementar `Renta.__getstate__`
        with self._candado:
            estado: dict[str, object] = self.__dict__.copy()
            estado.pop("_candado")
        return estado
        #raise NotImplementedError

    def __setstate__(self, estado: dict[str, object]) -> None:
        """Restaura el estado de una renta deserializada.

        Recupera los atributos almacenados mediante pickle
        y crea un nuevo candado para proteger las operaciones
        concurrentes de la instancia reconstruida.

        Args:
            estado: Diccionario con los atributos serializados
                de la renta.
        """
        # TODO E14: implementar `Renta.__setstate__`
        self.__dict__.update(estado)
        self._candado = threading.Lock()
        #raise NotImplementedError

    def __str__(self) -> str:
        """Devuelve una representación textual de la renta.

        Returns:
            Cadena con la clave, productora, fecha, estado
            y cantidad de líneas de la renta.
        """
        # TODO E07: implementar `Renta.__str__`
        return (
            f"{self.clave} | "
            f"{self.clave} | "
            f"{self.productora.nombre} | "
            f"{self.fecha} | "
            f"{self.estado} | "
            f"Líneas: {len(self.lineas)}"
        )
        #raise NotImplementedError
