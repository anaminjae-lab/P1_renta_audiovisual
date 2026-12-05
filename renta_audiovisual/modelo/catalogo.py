"""E09–E10. Catálogo (agregación) y tipos anidados/locales.

Referencias: construccion05.py (``*args`` y ``**kwargs``), demo.py (el todo
referencia partes que existen por sí mismas), jerarquia13.py (clase anidada),
p10_match.py (``match``).
"""

from .elemento import Equipo


class Inventario:
    """Agregación de equipos: los contiene, pero no los crea ni los destruye."""

    def __init__(self, *equipos: Equipo) -> None:
        """Inicializa el inventario con equipos existentes.

        Args:
            *equipos: Equipos opcionales que se agregan al inventario.

        Raises:
            ValueError: Si existen claves de equipos repetidas.
        """
        # TODO E09: implementar `Inventario.__init__`
        self.__equipos: dict[str, Equipo] = {}

        if equipos:
            self.agregar(*equipos)
        #raise NotImplementedError

    def agregar(self, *equipos: Equipo) -> int:
        """Agrega uno o varios equipos existentes al inventario.

        Args:
            *equipos: Equipos que se incorporarán al inventario.

        Returns:
            Cantidad de equipos agregados.

        Raises:
            ValueError: Si la clave de un equipo ya existe
                en el inventario.
        """
        # TODO E09: implementar `Inventario.agregar`
        for equipo in equipos:
            if equipo.clave in self.__equipos:
                raise ValueError(f"Clave repetida: {equipo.clave}")

            self.__equipos[equipo.clave] = equipo
        return len(equipos)
        #raise NotImplementedError

    def obtener(self, clave: str) -> Equipo:
        """Recupera un equipo del inventario mediante su clave.

        Args:
            clave: Identificador único del equipo.

        Returns:
            Referencia al equipo asociado a la clave.

        Raises:
            KeyError: Si la clave no existe en el inventario.
        """
        # TODO E09: implementar `Inventario.obtener`
        return self.__equipos[clave]
        #raise NotImplementedError

    def quitar(self, clave: str) -> Equipo:
        """Retira un equipo del inventario mediante su clave.

        Args:
            clave: Identificador único del equipo.

        Returns:
            Referencia al equipo retirado del inventario.

        Raises:
            KeyError: Si la clave no existe en el inventario.
        """
        # TODO E09: implementar `Inventario.quitar`
        return self.__equipos.pop(clave)
        #raise NotImplementedError

    def todos(self) -> tuple[Equipo, ...]:
        """Devuelve los equipos en orden de inserción.

        Returns:
            Tupla inmutable con las referencias a todos los
            equipos almacenados en el inventario.
        """
        # TODO E09: implementar `Inventario.todos`
        return tuple(self.__equipos.values())
        #raise NotImplementedError

    def __len__(self) -> int:
        """Devuelve la cantidad de equipos del inventario.

        Returns:
            Número de equipos almacenados en el inventario.
        """
        # TODO E09: implementar `Inventario.__len__`
        return len(self.__equipos)
        #raise NotImplementedError

    def buscar(self, **criterios: object) -> list[Equipo]:
        """Filtra los equipos mediante criterios combinables.

        Args:
            **criterios: Criterios de búsqueda por tipo,
                texto en el nombre y precio base máximo.

        Returns:
            Lista de equipos que cumplen todos los criterios,
            conservando el orden de inserción.

        Raises:
            ValueError: Si el criterio es desconocido o
                su valor tiene un tipo incorrecto.
        """
        # TODO E09: implementar `Inventario.buscar`
        resultados = list(self.__equipos.values())

        for criterio, valor in criterios.items():
            match criterio:
                case "tipo":
                    if not isinstance(valor, str):
                        raise ValueError("El tipo debe ser texto")

                    resultados = [
                        e for e in resultados
                        if e.tipo == valor
                    ]
                case "texto":
                    if not isinstance(valor, str):
                        raise ValueError("El criterio texto debe ser str")
                    resultados = [
                        e for e in resultados
                        if valor.lower() in e.nombre.lower()
                    ]

                case "precio_max":
                    if not isinstance(valor, (int, float)):
                        raise ValueError("El precio_max debe ser un numero")
                    resultados = [
                        e for e in resultados
                        if e.precio_base <= valor
                    ]
                case _:
                    raise ValueError(f"El criterio no existe: {criterio}")
        return resultados
        #raise NotImplementedError

    def ordenados(self, por: str = "nombre", descendente: bool = False) -> list[Equipo]:
        """Ordena por ``"nombre"``, ``"precio"`` o ``"clave"`` usando ``key=lambda``."""
        # TODO E09: implementar `Inventario.ordenados`
        match por:
            case "nombre":
                return sorted(self.__equipos.values(),
                              key=lambda e: e.nombre,
                              reverse=descendente,
                              )
            case "precio":
                return sorted(self.__equipos.values(),
                              key=lambda e: e.precio_base,
                              reverse=descendente,
                              )
            case "clave":
                return sorted(self.__equipos.values(),
                              key=lambda e: e.clave,
                              reverse=descendente,
                              )
            case _:
                raise ValueError(f"Criterio desconocido {por}")

        #raise NotImplementedError

    def resumen_por_tipo(self) -> dict[str, int]:
        """Cuenta los equipos del inventario mediante una clase local.

        Utiliza un acumulador para registrar la cantidad de equipos
        existentes de cada tipo.

        Returns:
            Diccionario con el tipo de equipo como clave y su
            cantidad como valor. Si el inventario está vacío,
            devuelve un diccionario vacío.
        """
        class Acumulador:
            """Clase local que contabiliza los equipos por tipo.

            Attributes:
                cuentas: Diccionario con las cantidades por tipo.
            """

            def __init__(self) -> None:
                """Inicializa el diccionario de cantidades vacío."""
                self.cuentas: dict[str, int] = {}

            def sumar(self, tipo: str) -> None:
                """Incrementa la cantidad correspondiente a un tipo.

                Args:
                    tipo: Identificador del tipo de equipo.
                """
                self.cuentas[tipo] = self.cuentas.get(tipo, 0) + 1
        # TODO E10: implementar `Inventario.resumen_por_tipo`
        acumulador = Acumulador()
        for equipo in self.__equipos.values():
            acumulador.sumar(equipo.tipo)

        return acumulador.cuentas
        #raise NotImplementedError
