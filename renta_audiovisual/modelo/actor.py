"""E06. Actor del dominio y jerarquía de niveles.

Referencias: construccion08.py (Singleton con ``__new__``), jerarquia07.py
(polimorfismo sobre una ABC), construccion09.py (constructor alternativo con
@classmethod), persona04.py (privado + propiedad de solo lectura).
"""

from abc import ABC, abstractmethod
from typing import ClassVar

from .clave import Clave


class Nivel(ABC):
    """Clase abstracta que representa el nivel de una productora.

       Cada subclase mantiene una instancia única mediante el patrón
       Singleton y define su propio porcentaje de descuento.

       Attributes:
           NOMBRE: Nombre identificador del nivel.
           _instancia: Instancia única almacenada por cada subclase.
       """
    NOMBRE: ClassVar[str] = ""
    _instancia: ClassVar["Nivel | None"] = None

    def __new__(cls) -> "Nivel":
        """Crea o recupera la instancia única de cada subclase.

            Implementa el patrón Singleton para evitar la creación
            de múltiples instancias del mismo nivel.

            Returns:
                Nivel: Instancia única de la subclase correspondiente.
            """
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
        return cls._instancia
        # TODO E06: implementar `Nivel.__new__`
        #raise NotImplementedError

    @abstractmethod
    def descuento(self) -> float:
        """Obtiene la fracción de descuento correspondiente al nivel.

            Cada subclase concreta debe implementar este método.

            Returns:
                float: Fracción de descuento entre 0.0 y 1.0.
            """

    @staticmethod
    def desde_nombre(nombre: str) -> "Nivel":
        """Obtiene la instancia única del nivel indicado.

            Args:
                nombre: Nombre del nivel BASICO, PLATA u ORO.

            Returns:
                Nivel: Instancia correspondiente al nombre recibido.

            Raises:
                ValueError: Si el nombre no corresponde a un nivel válido.
            """
        # TODO E06: implementar `Nivel.desde_nombre`
        match nombre.strip().upper():
            case "BASICO":
                return Basico()
            case "PLATA":
                return Plata()
            case "ORO":
                return Oro()
            case _:
                raise (
                    ValueError(f"Nivel invalido: {nombre}"))
        #raise NotImplementedError

    def __str__(self) -> str:
        """Devuelve la representación textual del nivel.

            Returns:
                str: Nombre del nivel almacenado en NOMBRE.
            """
        return self.NOMBRE


class Basico(Nivel):
    """Nivel básico de una productora, sin descuento.

        Attributes:
            NOMBRE: Identificador BASICO.
            _instancia: Instancia única de Basico.
        """
    NOMBRE = "BASICO"
    _instancia = None

    def descuento(self) -> float:
        """Obtiene el descuento del nivel básico.

            Returns:
                float: 0.0, equivalente al 0 % de descuento.
            """
        # TODO E06: implementar `Basico.descuento`
        return 0.0
        #raise NotImplementedError


class Plata(Nivel):
    """Nivel intermedio de una productora.

        Attributes:
            NOMBRE: Identificador PLATA.
            _instancia: Instancia única de Plata.
        """
    NOMBRE = "PLATA"
    _instancia = None

    def descuento(self) -> float:
        """Obtiene el descuento del nivel plata.

            Returns:
                float: 0.05, equivalente al 5 % de descuento.
            """
        # TODO E06: implementar `Plata.descuento`
        return 0.05
        #raise NotImplementedError


class Oro(Nivel):
    """Nivel superior de una productora.

        Attributes:
            NOMBRE: Identificador ORO.
            _instancia: Instancia única de Oro.
        """
    NOMBRE = "ORO"
    _instancia = None

    def descuento(self) -> float:
        """Obtiene el descuento del nivel oro.

            Returns:
                float: 0.10, equivalente al 10 % de descuento.
            """
        # TODO E06: implementar `Oro.descuento`
        return 0.10
        #raise NotImplementedError


class Productora:
    """Representa una productora que renta equipo audiovisual.

        Cada productora posee una clave identificadora, un nombre,
        un correo electrónico y un nivel que determina su descuento.

        Attributes:
            PREFIJO: Prefijo utilizado para generar claves PRD.
            __clave: Clave identificadora de solo lectura.
            _nombre: Nombre de la productora.
            _correo: Correo electrónico de la productora.
            _nivel: Instancia de Nivel asociada a la productora.
        """
    PREFIJO: ClassVar[str] = "PRD"

    def __init__(
        self, nombre: str, correo: str, nivel: Nivel | None = None, clave: str | None = None
    ) -> None:
        """Inicializa una productora con sus datos y nivel.

        Args:
            nombre: Nombre de la productora.
            correo: Correo electrónico de contacto.
            nivel: Nivel asignado. Si es None, utiliza Basico.
            clave: Clave identificadora. Si es None, genera una nueva.

        Raises:
            ValueError: Si el nombre, correo o clave son inválidos.
        """
        # TODO E06: implementar `Productora.__init__`
        self.nombre = nombre
        self.correo = correo
        self.nivel = Basico() if nivel is None else nivel
        if clave is None:
            self.__clave = Clave.siguiente(self.PREFIJO)
        else:
            if(
                not Clave.es_valida(clave)
                or clave[:3] != self.PREFIJO
            ):
                raise ValueError("Clave invalida")
            Clave.registrar(clave)
            self.__clave = clave
        #raise NotImplementedError

    @classmethod
    def desde_texto(cls, texto: str) -> "Productora":
        """Construye una productora a partir de una cadena de texto.

        Interpreta los datos separados por punto y coma con el
        formato nombre;correo;nivel.

        Args:
            texto: Cadena que contiene los datos de la productora.

        Returns:
            Productora: Nueva instancia construida con los datos.

        Raises:
            ValueError: Si el formato, los datos o el nivel son inválidos.
        """
        # TODO E06: implementar `Productora.desde_texto`
        partes = texto.split(";")

        if len(partes) != 3:
            raise ValueError("El texto debe contener tres partes")
        nombre, correo, nivel = partes
        return cls(nombre, correo, Nivel.desde_nombre(nivel))
        #raise NotImplementedError

    @property
    def clave(self) -> str:
        """Obtiene la clave identificadora de la productora.

        Es una propiedad de solo lectura cuyo atributo interno
        utiliza name mangling.

        Returns:
            str: Clave identificadora de la productora.
        """
        # TODO E06: implementar `Productora.clave`
        return self.__clave
        #raise NotImplementedError

    @property
    def nombre(self) -> str:
        """Obtiene el nombre de la productora.

        Returns:
            str: Nombre almacenado en el atributo _nombre.
        """
        # TODO E06: implementar `Productora.nombre`
        return self._nombre
        #raise NotImplementedError

    @nombre.setter
    def nombre(self, valor: str) -> None:
        """Asigna y valida el nombre de la productora.

        Elimina los espacios extremos antes de almacenar el nombre.

        Args:
            valor: Nuevo nombre de la productora.

        Raises:
            ValueError: Si el nombre está vacío o contiene
                únicamente espacios.
        """
        # TODO E06: implementar `Productora.nombre`
        valor = valor.strip()

        if not valor:
            raise ValueError("El nombre no puede estar vacio")

        self._nombre = valor
        #raise NotImplementedError

    @property
    def correo(self) -> str:
        """Obtiene el correo electrónico de la productora.

        Returns:
            str: Correo almacenado en el atributo _correo.
        """
        # TODO E06: implementar `Productora.correo`
        return self._correo
        #raise NotImplementedError

    @correo.setter
    def correo(self, valor: str) -> None:
        """Asigna y valida el correo electrónico de la productora.

        Normaliza el correo antes de almacenarlo en el atributo
        _correo.

        Args:
            valor: Nuevo correo electrónico.

        Raises:
            ValueError: Si el correo no cumple las condiciones
                de validación establecidas.
        """
        valor = valor.strip()
        if valor.count("@") != 1:
            raise ValueError("correo invalido")

        usuario, dominio = valor.split("@")
        if not usuario or not dominio:
            raise ValueError("Correo invalido")

        self._correo = valor
        # TODO E06: implementar `Productora.correo`
        #raise NotImplementedError

    @property
    def nivel(self) -> Nivel:
        """Obtiene el nivel actual de la productora.

        Returns:
            Nivel: Instancia del nivel asociado a la productora.
        """
        # TODO E06: implementar `Productora.nivel`
        return self._nivel
        #raise NotImplementedError

    @nivel.setter
    def nivel(self, valor: Nivel) -> None:
        """Asigna el nivel de la productora.

        Valida que el objeto recibido pertenezca a la jerarquía
        de Nivel antes de almacenarlo en el atributo _nivel.

        Args:
            valor: Instancia de Nivel que se desea asignar.
        """
        # TODO E06: implementar `Productora.nivel`
        if not isinstance(valor, Nivel):
            raise ValueError("Nivel invalido")
        self._nivel = valor
        #raise NotImplementedError

    def descuento(self) -> float:
        """Obtiene el descuento correspondiente al nivel actual.

        Delega la operación al método descuento del objeto Nivel,
        aplicando polimorfismo sin utilizar condicionales.

        Returns:
            float: Fracción de descuento correspondiente al nivel.
        """
        # TODO E06: implementar `Productora.descuento`
        return self.nivel.descuento()
        #raise NotImplementedError

    def __str__(self) -> str:
        """Devuelve la representación textual de la productora.

        Returns:
            str: Cadena que representa los datos de la productora.
        """
        return f"{self.clave} {self.nombre} [{self.nivel}]"
