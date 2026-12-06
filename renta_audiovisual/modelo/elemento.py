"""E04–E05. Clase base abstracta, capacidades (mixins) y subtipos.

Referencias: jerarquia05.py (especialización), jerarquia06.py (ABC),
jerarquia11.py y jerarquia12.py (herencia múltiple y colisión de métodos),
encapsulacion03.py (propiedad calculada), persona03.py (name mangling),
p10_match.py (``match``).
"""

from abc import abstractmethod
from math import isfinite
from typing import ClassVar

from .clave import Clave
from .contrato import Tarifable


class Equipo(Tarifable):
    """Representa la abstracción de un equipo audiovisual rentable.

    Hereda el contrato Tarifable y establece las propiedades,
    validaciones y operaciones comunes de los equipos.

    Delega el factor de cotización y el atributo distintivo
    a sus subtipos mediante métodos abstractos.

    Attributes:
        PREFIJO: Prefijo identificador del subtipo.
        __clave: Identidad privada del equipo.
        _nombre: Nombre descriptivo del equipo.
        _precio_base: Precio base de renta por día.
    """
    #: Prefijo identificador definido por cada subtipo.
    PREFIJO: ClassVar[str] = ""

    def __init__(
            self,
            nombre: str,
            precio_base: float,
            clave: str | None = None
    ) -> None:
        """Inicializa los atributos comunes de un equipo.

        Valida el nombre y el precio base mediante sus propiedades.
        Genera una clave nueva o registra una clave existente.

        Args:
            nombre: Nombre descriptivo del equipo.
            precio_base: Precio base de renta por día.
            clave: Identificador existente opcional.

        Raises:
            ValueError: Si el nombre, el precio base o la clave
                incumplen las reglas de validación.
        """
        self.nombre = nombre
        self.precio_base = precio_base

        if clave is None:
            self.__clave = Clave.siguiente(self.PREFIJO)
        else:
            if(
                not Clave.es_valida(clave)
                or clave[:3] != self.PREFIJO
            ):
                raise ValueError("Clave invalida para este tipo de equipo")

            Clave.registrar(clave)
            self.__clave = clave
        # TODO E04: implementar `Equipo.__init__`
        #raise NotImplementedError

    @property
    def clave(self) -> str:
        """Obtiene la identidad del equipo.

        Es una propiedad de solo lectura que protege el atributo
        privado __clave mediante name mangling.

        Returns:
            Clave identificadora del equipo.
        """
        return self.__clave
        # TODO E04: implementar `Equipo.clave`
        #raise NotImplementedError

    @property
    def nombre(self) -> str:
        """Obtiene el nombre descriptivo del equipo.

        Returns:
            Nombre almacenado en el atributo protegido _nombre.
        """
        return self._nombre
        # TODO E04: implementar `Equipo.nombre`
        #raise NotImplementedError

    @nombre.setter
    def nombre(self, valor: str) -> None:
        """Valida y establece el nombre del equipo.

        Elimina los espacios al inicio y al final del nombre.

        Args:
            valor: Nuevo nombre del equipo.

        Raises:
            ValueError: Si el nombre queda vacío después
                de eliminar los espacios.
        """
        nombre_limpio = valor.strip()

        if not nombre_limpio:
            raise ValueError("El nombre no puede estar vacio")

        self._nombre = nombre_limpio
        # TODO E04: implementar `Equipo.nombre`
        #raise NotImplementedError

    @property
    def precio_base(self) -> float:
        """Obtiene el precio base de renta por día.

        Returns:
            Precio almacenado en el atributo protegido _precio_base.
        """
        return self._precio_base
        # TODO E04: implementar `Equipo.precio_base`
        #raise NotImplementedError

    @precio_base.setter
    def precio_base(self, valor: float) -> None:
        """Valida y establece el precio base del equipo.

        Args:
            valor: Nuevo precio base de renta por día.

        Raises:
            ValueError: Si el precio no es positivo o finito.
        """
        if not isfinite(valor) or valor <= 0:
            raise ValueError("El precio base debe ser positivo y finito")

        self._precio_base = valor
        # TODO E04: implementar `Equipo.precio_base`
        #raise NotImplementedError

    @property
    def tipo(self) -> str:
        """Obtiene el tipo de equipo a partir de su prefijo.

        Returns:
            Prefijo identificador del subtipo.
        """
        return self.PREFIJO

    def recargo(self) -> float:
        """Devuelve el recargo base de un equipo sin capacidades.

        Returns:
            0.0, correspondiente a la ausencia de recargos.
        """
        return 0.0

    @abstractmethod
    def factor(self) -> float:
        """Define el factor multiplicativo de cada subtipo.

        Debe implementarse en las clases concretas de equipos.

        Returns:
            Factor utilizado para calcular la tarifa.
        """
    @abstractmethod
    def valor_atributo(self) -> int:
        """Define el acceso al atributo distintivo del subtipo.

        Permite recuperar el valor necesario para reconstruir
        y persistir cada tipo de equipo.

        Returns:
            Valor entero del atributo distintivo.
        """

    def _calcular(self, dias: int) -> float:
        """Calcula la tarifa del equipo para el número de días indicado.

        Utiliza el precio base, el factor del subtipo y los recargos
        correspondientes a sus capacidades.

        Args:
            dias: Número de días de renta previamente validado.

        Returns:
            Importe de la renta antes de aplicar el IVA.
        """
        subtotal = self.precio_base * dias
        total = subtotal * self.factor() * (1 + self.recargo())
        return self.redondear(total)
        # TODO E04: implementar `Equipo._calcular`
        #raise NotImplementedError

    def copiar(self) -> "Equipo":
        """Crea un objeto equivalente con clave NUEVA (identidad distinta)."""
        return Equipo.crear(
            self.tipo,
            self.nombre,
            self.precio_base,
            self.valor_atributo()
        )
        # TODO E05: implementar `Equipo.copiar`
        #raise NotImplementedError

    @staticmethod
    def crear(
        prefijo: str, nombre: str, precio_base: float, valor: int, clave: str | None = None
    ) -> "Equipo":
        """Fábrica polimórfica: reconstruye el subtipo correcto según el prefijo.

        Raises:
            ValueError: si el prefijo no corresponde a ningún subtipo.
        """
        match prefijo:
            case "CAM":
                return Camara(nombre, precio_base, valor, clave)

            case "ILU":
                return Iluminacion(nombre, precio_base, valor, clave)

            case "AUD":
                return Audio(nombre, precio_base, valor, clave)

            case _:
                raise ValueError(f"Prefijo desconocido: {prefijo}")
        # TODO E05: implementar `Equipo.crear`
        #raise NotImplementedError

    def __str__(self) -> str:
        """Genera una representación legible del equipo.

        Returns:
            Cadena con la clave, el nombre y el precio base
            por día expresado con dos decimales.
        """
        return f"{self.clave} {self.nombre} (${self.precio_base:.2f}/día)"


class Capacidad:
    """Raíz de las capacidades: termina la cadena cooperativa de ``super()``."""

    def recargo(self) -> float:
        """Recargo neutro."""
        return 0.0

    def etiquetas(self) -> list[str]:
        """Etiquetas acumuladas por la cadena de ``super()``."""
        return []


class Asegurable(Capacidad):
    """Capacidad: incluye póliza contra daño."""

    RECARGO: ClassVar[float] = 0.10 # TODO E05: valor por deducir de los ejemplos (§6)

    def recargo(self) -> float:
        """Devuelve el recargo correspondiente al seguro contra daños."""
        # TODO E05: implementar `Asegurable.recargo`
        return Asegurable.RECARGO
        #raise NotImplementedError

    def etiquetas(self) -> list[str]:
        """Agrega la etiqueta asegurable y continúa la cadena cooperativa de super()."""
        # TODO E05: implementar `Asegurable.etiquetas`
        return ["asegurable"] + super().etiquetas()
       # raise NotImplementedError


class Transportable(Capacidad):
    """Capacidad: incluye estuche y traslado."""

    RECARGO: ClassVar[float] = 0.05 # TODO E05: valor por deducir de los ejemplos (§6)

    def recargo(self) -> float:
        """Devuelve el recargo correspondiente al estuche y traslado."""
        # TODO E05: implementar `Transportable.recargo`
        return Transportable.RECARGO
        # raise NotImplementedError

    def etiquetas(self) -> list[str]:
        """Agrega la etiqueta transportable y continúa la cadena cooperativa de super()."""
        # TODO E05: implementar `Transportable.etiquetas`
        return ["transportable"] + super().etiquetas()
        #raise NotImplementedError


class Camara(Asegurable, Equipo):
    """Cámara de cine o fotografía. Atributo ``resolucion_mp`` (megapíxeles) entre 8 y 100."""

    # TODO E05: declarar las capacidades que hereda y su orden (§6 y prueba 05)

    PREFIJO: ClassVar[str] = "CAM"
    MINIMO: ClassVar[int] = 8
    MAXIMO: ClassVar[int] = 100
    ESCALA: ClassVar[int] = 100 # TODO E05: valor por deducir de los ejemplos (§6)

    def __init__(self, nombre: str, precio_base: float, resolucion_mp: int, clave: str | None = None) -> None:
        """Inicializa una cámara con nombre, precio base, resolución y clave opcional."""
        # TODO E05: implementar `Camara.__init__`
        super().__init__(nombre, precio_base, clave)
        self.resolucion_mp = resolucion_mp
        #raise NotImplementedError

    @property
    def resolucion_mp(self) -> int:
        """Devuelve la resolución de la cámara en megapíxeles.

        La propiedad admite valores entre 8 y 100, inclusive.

        Raises:
            ValueError: al asignar un valor fuera del rango permitido.
        """
        return self._resolucion_mp
        # TODO E05: implementar `Camara.resolucion_mp`
        #raise NotImplementedError

    @resolucion_mp.setter
    def resolucion_mp(self, valor: int) -> None:
        """Establece la resolución de la cámara en megapíxeles.

        Raises:
            ValueError: si la resolución está fuera del rango de 8 a 100.
        """
        if not self.MINIMO <= valor <= self.MAXIMO:
            raise ValueError(
                "resolucion debe ser entre 8 y 100"
            )
        self._resolucion_mp = valor
        # TODO E05: implementar `Camara.resolucion_mp`
        #raise NotImplementedError

    def factor(self) -> float:
        """Factor propio del subtipo; depende de ``resolucion_mp`` y de ``ESCALA``."""
        return 1 + self.resolucion_mp / self.ESCALA
        # TODO E05: implementar `Camara.factor`
        #raise NotImplementedError

    def valor_atributo(self) -> int:
        """Devuelve la resolución en megapíxeles para la persistencia del equipo."""
        # TODO E05: implementar `Camara.valor_atributo`
        return self.resolucion_mp
        #raise NotImplementedError


class Iluminacion(Transportable, Equipo):
    """Luminaria de estudio. Atributo ``potencia_w`` (watts) entre 50 y 2000."""

    # TODO E05: declarar las capacidades que hereda y su orden (§6 y prueba 05)

    PREFIJO: ClassVar[str] = "ILU"
    MINIMO: ClassVar[int] = 50
    MAXIMO: ClassVar[int] = 2000
    ESCALA: ClassVar[int] = 2000 # TODO E05: valor por deducir de los ejemplos (§6)

    def __init__(self, nombre: str, precio_base: float, potencia_w: int, clave: str | None = None) -> None:
        """Inicializa una luminaria con nombre, precio base, potencia y clave opcional."""
        # TODO E05: implementar `Iluminacion.__init__`
        super().__init__(nombre, precio_base, clave)
        self.potencia_w = potencia_w
        #raise NotImplementedError

    @property
    def potencia_w(self) -> int:
        """Devuelve la potencia de la luminaria en watts.

        La propiedad admite valores entre 50 y 2000, inclusive.

        Raises:
            ValueError: al asignar un valor fuera del rango permitido.
        """
        # TODO E05: implementar `Iluminacion.potencia_w`
        return self._potencia_w
        #raise NotImplementedError

    @potencia_w.setter
    def potencia_w(self, valor: int) -> None:
        """Establece la potencia de la luminaria en watts.

        Raises:
            ValueError: si la potencia está fuera del rango de 50 a 2000.
        """
        if not 50 <= valor <= 2000:
            raise ValueError("potencia debe ser entre 50 y 2000")
        self._potencia_w = valor
        # TODO E05: implementar `Iluminacion.potencia_w`
        #raise NotImplementedError

    def factor(self) -> float:
        """Factor propio del subtipo; depende de ``potencia_w`` y de ``ESCALA``."""
        # TODO E05: implementar `Iluminacion.factor`
        return 1 + self.potencia_w / self.ESCALA
        #raise NotImplementedError

    def valor_atributo(self) -> int:
        """Devuelve la potencia en watts para la persistencia del equipo."""
        # TODO E05: implementar `Iluminacion.valor_atributo`
        return self.potencia_w
        #raise NotImplementedError


class Audio(Asegurable, Transportable, Equipo):
    """Consola o kit de audio. Atributo ``canales`` (canales) entre 1 y 32."""

    # TODO E05: declarar las capacidades que hereda y su orden (§6 y prueba 05)

    PREFIJO: ClassVar[str] = "AUD"
    MINIMO: ClassVar[int] = 1
    MAXIMO: ClassVar[int] = 32
    ESCALA: ClassVar[int] = 32 # TODO E05: valor por deducir de los ejemplos (§6)

    def __init__(self, nombre: str, precio_base: float, canales: int, clave: str | None = None) -> None:
        """Inicializa un equipo de audio con nombre, precio base, canales y clave opcional."""
        # TODO E05: implementar `Audio.__init__`
        super().__init__(nombre, precio_base, clave)
        self.canales = canales
        #raise NotImplementedError

    @property
    def canales(self) -> int:
        """Devuelve el número de canales del equipo de audio.

        La propiedad admite valores entre 1 y 32, inclusive.

        Raises:
            ValueError: al asignar un valor fuera del rango permitido.
        """
        # TODO E05: implementar `Audio.canales`
        return self._canales
        #raise NotImplementedError

    @canales.setter
    def canales(self, valor: int) -> None:
        """Establece el número de canales del equipo de audio.

        Raises:
            ValueError: si el número de canales está fuera del rango de 1 a 32.
        """
        # TODO E05: implementar `Audio.canales`
        if not self.MINIMO <= valor <= self.MAXIMO:
            raise ValueError(
                "canales debe ser entre 1 y 32"
            )
        self._canales = valor
        #raise NotImplementedError

    def factor(self) -> float:
        """Factor propio del subtipo; depende de ``canales`` y de ``ESCALA``."""
        # TODO E05: implementar `Audio.factor`
        return 1 + self.canales / self.ESCALA
        #raise NotImplementedError

    def valor_atributo(self) -> int:
        """Devuelve el número de canales para la persistencia del equipo."""
        # TODO E05: implementar `Audio.valor_atributo`
        return self.canales
        #raise NotImplementedError

    def recargo(self) -> float:
        """Combina los recargos de Asegurable y Transportable.

        Resuelve explícitamente la colisión de métodos heredados
        mediante la suma de los recargos de ambas capacidades.
        """
        # TODO E05: implementar `Audio.recargo`
        return Asegurable.recargo(self) + Transportable.recargo(self)
        #raise NotImplementedError
