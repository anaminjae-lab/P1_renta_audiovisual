"""E03. Identidad de los objetos: claves ``PPP-0000``.

Referencias: construccion03.py (contador como atributo de clase),
construccion09.py (@classmethod / @staticmethod), thread07.py (sincronización).
"""

import threading
from typing import ClassVar


class Clave:
    """Genera y valida claves de identificación de objetos.

    Utiliza el formato PPP-0000, compuesto por un prefijo
    de tres letras mayúsculas y cuatro dígitos.

    Mantiene contadores independientes por prefijo y utiliza
    un candado para sincronizar su actualización entre hilos.

    Attributes:
        _contadores: Diccionario de contadores por prefijo.
        _candado: Mecanismo de exclusión mutua entre hilos.
    """
    #: Contadores compartidos por prefijo.
    _contadores: ClassVar[dict[str, int]] = {}
    #: Candado que protege la actualización de los contadores.
    _candado: ClassVar[threading.Lock] = threading.Lock()

    @staticmethod
    def es_valida(texto: str) -> bool:
        """Comprueba si una clave cumple el formato PPP-0000.

        Args:
            texto: Cadena que se desea validar.

        Returns:
            True si contiene tres letras mayúsculas, un guion
            y cuatro dígitos; False en caso contrario.
        """
        # TODO E03: implementar `Clave.es_valida`
        return (
            len(texto) == 8
            and all("A" <= letra <= "Z" for letra in texto[:3])
            and texto[3] ==  "-"
            and all("0" <= digito <= "9" for digito in texto[4:])
        )
        #raise NotImplementedError

    @classmethod
    def siguiente(cls, prefijo: str) -> str:
        """Genera la siguiente clave correspondiente a un prefijo.

        Incrementa el contador compartido dentro de una sección
        crítica protegida mediante un candado.

        Args:
            prefijo: Tres letras mayúsculas que identifican
                el tipo de objeto.

        Returns:
            Clave generada a partir del prefijo y su contador.

        Raises:
            ValueError: Si el prefijo no contiene exactamente
                tres letras mayúsculas.
        """
        if len(prefijo) != 3 or not all(
            "A" <= letra <= "Z" for letra in prefijo
        ):
            raise ValueError("El prefijo debe contener 3 letras mayusculas")

        with cls._candado:
            numero = cls._contadores.get(prefijo,0) + 1
            cls._contadores[prefijo] = numero

        return f"{prefijo}-{numero:04d}"
        # TODO E03: implementar `Clave.siguiente`
        #raise NotImplementedError

    @classmethod
    def registrar(cls, clave: str) -> None:
        """Registra una clave existente para evitar su reutilización.

        Actualiza el contador del prefijo con el mayor valor
        entre el contador actual y el número de la clave recibida.
        La actualización se protege mediante un candado.

        Args:
            clave: Clave existente que se desea registrar.

        Raises:
            ValueError: Si la clave no cumple el formato requerido.
        """
        if not cls.es_valida(clave):
            raise ValueError("Clave no valida")

        prefijo = clave[:3]
        numero = int(clave[4:])

        with cls._candado:
            actual = cls._contadores.get(prefijo,0)
            cls._contadores[prefijo] = max(actual, numero)
        # TODO E03: implementar `Clave.registrar`
        #raise NotImplementedError

    @classmethod
    def reiniciar(cls) -> None:
        """Reinicia los contadores de todos los prefijos.

        Elimina los contadores almacenados mediante una operación
        protegida por un candado.

        Se utiliza principalmente para aislar las pruebas.
        """
        with cls._candado:
            cls._contadores.clear()
