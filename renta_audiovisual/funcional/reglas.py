"""E11. Programación funcional: reglas invocables y combinables.

Referencias: construccion15.py (objetos invocables con ``__call__``),
jerarquia10b.py (funciones como valores), uso de ``lambda`` en los ejemplos.
"""

from collections.abc import Callable, Iterable

from ..modelo.elemento import Equipo

Predicado = Callable[[Equipo], bool]


class Regla:
    """Predicado con nombre; se usa como función: ``regla(equipo)``."""

    def __init__(self, predicado: Predicado, nombre: str = "regla") -> None:
        """Inicializa una regla con un predicado y un nombre descriptivo.

        Almacena el objeto invocable que evaluará los equipos
        y el nombre que identifica la regla.
        """
        self._predicado = predicado
        self.nombre = nombre

    def __call__(self, equipo: Equipo) -> bool:
        """Evalúa el predicado almacenado sobre el equipo recibido.

        Devuelve True si el equipo cumple la regla o False
        en caso contrario.
        """
        # TODO E11: implementar `Regla.__call__`
        return self._predicado(equipo)
        #raise NotImplementedError

    def y(self, otra: "Regla") -> "Regla":
        """Combina dos reglas mediante una conjunción lógica.

        Devuelve una nueva regla que se cumple únicamente
        cuando ambas reglas son verdaderas para el equipo.
        """
        # TODO E11: implementar `Regla.y`
        return Regla(
            lambda equipo: self(equipo) and otra(equipo),
            f"({self.nombre} Y {otra.nombre})",
        )
        #raise NotImplementedError

    def o(self, otra: "Regla") -> "Regla":
        """Combina dos reglas mediante una disyunción lógica.

        Devuelve una nueva regla que se cumple cuando al menos
        una de las dos reglas es verdadera para el equipo.
        """
        # TODO E11: implementar `Regla.o`
        return Regla(
            lambda equipo: self(equipo) or otra(equipo),
            f"({self.nombre} O {otra.nombre})",
        )
        #raise NotImplementedError

    def negar(self) -> "Regla":
        """Construye una nueva regla que niega la regla actual.

        Devuelve una regla cuyo resultado es el valor lógico
        contrario al obtenido por la regla original.
        """
        # TODO E11: implementar `Regla.negar`
        return Regla(
            lambda equipo: not self(equipo),
            f"NO ({self.nombre})",
        )
        #raise NotImplementedError

    def __str__(self) -> str:
        """Devuelve el nombre descriptivo de la regla."""
        return self.nombre


def precio_maximo(limite: float) -> Regla:
    """Crea una regla que limita el precio base de un equipo.

    La lambda captura el límite recibido y devuelve True
    cuando el precio base es menor o igual a dicho límite.
    """
    # TODO E11: implementar `precio_maximo`
    return Regla(
        lambda equipo: equipo.precio_base <= limite,
        f"Precio máximo {limite}",
    )
    #raise NotImplementedError


def de_tipo(prefijo: str) -> Regla:
    """Crea una regla que selecciona equipos por su tipo.

    La lambda captura el prefijo recibido y devuelve True
    cuando coincide con el tipo del equipo evaluado.
    """
    # TODO E11: implementar `de_tipo`
    return Regla(
        lambda equipo: equipo.tipo == prefijo,
        f"Tipo {prefijo}",
    )
    #raise NotImplementedError


def filtrar(equipos: Iterable[Equipo], regla: Callable[[Equipo], bool]) -> list[Equipo]:
    """Selecciona los equipos que cumplen la regla recibida.

    Recibe un iterable de equipos y un predicado invocable.
    Devuelve una nueva lista con los equipos que cumplen
    la condición, conservando su orden original.
    """
    # TODO E11: implementar `filtrar`
    return [equipo for equipo in equipos if regla(equipo)]
    #raise NotImplementedError


def aplicar(equipos: Iterable[Equipo], funcion: Callable[[Equipo], float]) -> list[float]:
    """Transforma cada equipo mediante la función recibida.

    Devuelve una nueva lista con los valores numéricos
    obtenidos al aplicar la función a cada equipo,
    conservando el orden original.
    """
    # TODO E11: implementar `aplicar`
    return [funcion(equipo) for equipo in equipos]
    #raise NotImplementedError
