"""E13. Repositorios SQLite con SQL explícito y mapeo de filas.

Referencias: jerarquia06.py (contrato abstracto), elemento.py
(reconstrucción polimórfica con ``Equipo.crear``).
"""

import sqlite3
from abc import ABC, abstractmethod
from datetime import date, datetime

from ..modelo.actor import Nivel, Productora
from ..modelo.elemento import Equipo
from ..modelo.transaccion import Renta
from .conexion import transaccion


class Repositorio[T](ABC):
    """Contrato genérico de repositorio (la anotación ``[T]`` es sólo de tipos)."""

    def __init__(self, con: sqlite3.Connection) -> None:
        """Inicializa el repositorio con una conexión a SQLite.

        Args:
            con: Conexión activa a la base de datos.
        """
        self._con = con

    @abstractmethod
    def guardar(self, objeto: T) -> None:
        """Inserta o actualiza (upsert)."""

    @abstractmethod
    def obtener(self, clave: str) -> T | None:
        """Busca por clave."""

    @abstractmethod
    def todos(self) -> list[T]:
        """Recupera todos."""

    @abstractmethod
    def _mapear(self, fila: sqlite3.Row) -> T:
        """Convierte una fila en objeto."""


class RepositorioEquipo(Repositorio[Equipo]):
    """Persistencia de equipos (los tres subtipos en una tabla)."""

    _UPSERT = (
        "INSERT INTO equipos (clave, tipo, nombre, precio_base, atributo) "
        "VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(clave) DO UPDATE SET nombre = excluded.nombre, "
        "precio_base = excluded.precio_base, atributo = excluded.atributo"
    )

    @staticmethod
    def _parametros(e: Equipo) -> tuple[str, str, str, float, int]:
        """Obtiene los valores necesarios para persistir un equipo.

        Args:
            e: Equipo del que se extraen los atributos.

        Returns:
            Tupla con clave, tipo, nombre, precio base y atributo.
        """
        return (e.clave, e.tipo, e.nombre, e.precio_base, e.valor_atributo())

    def guardar(self, objeto: Equipo) -> None:
        """Inserta o actualiza un equipo en SQLite.

        Args:
            objeto: Equipo que se desea persistir.

        Raises:
            sqlite3.Error: Si falla la operación de persistencia.
        """
        # TODO E13: implementar `RepositorioEquipo.guardar`
        with transaccion(self._con) as con:
            con.execute(self._UPSERT, self._parametros(objeto))
        #raise NotImplementedError

    def guardar_varios(self, objetos: list[Equipo]) -> None:
        """Inserta o actualiza varios equipos en una sola transacción.

        Args:
            objetos: Lista de equipos que se desean persistir.

        Raises:
            sqlite3.Error: Si falla alguna operación de persistencia.
        """
        # TODO E13: implementar `RepositorioEquipo.guardar_varios`
        with transaccion(self._con) as con:
            con.executemany(
                self._UPSERT,
                [self._parametros(e) for e in objetos],
            )
        #raise NotImplementedError

    def obtener(self, clave: str) -> Equipo | None:
        """Recupera un equipo de SQLite mediante su clave.

        Args:
            clave: Identificador único del equipo.

        Returns:
            Equipo reconstruido o None si no existe.

        Raises:
            sqlite3.Error: Si falla la consulta.
        """
        # TODO E13: implementar `RepositorioEquipo.obtener`
        fila = self._con.execute(
            "SELECT * FROM equipos WHERE clave = ?",
            (clave,),
        ).fetchone()

        return self._mapear(fila) if fila is not None else None
        #raise NotImplementedError

    def todos(self) -> list[Equipo]:
        """Recupera todos los equipos almacenados en SQLite.

        Returns:
            Lista de equipos reconstruidos y ordenados por clave.
            Lista vacía si no existen registros.

        Raises:
            sqlite3.Error: Si falla la consulta.
        """
        # TODO E13: implementar `RepositorioEquipo.todos`
        filas = self._con.execute(
            "SELECT * FROM equipos ORDER BY clave"
        ).fetchall()

        return [self._mapear(fila) for fila in filas]
        #raise NotImplementedError

    def _mapear(self, fila: sqlite3.Row) -> Equipo:
        """Reconstruye polimórficamente un equipo desde SQLite.

        Args:
            fila: Registro de SQLite con los atributos del equipo.

        Returns:
            Instancia del subtipo correspondiente al tipo almacenado.

        Raises:
            ValueError: Si el tipo o los atributos no son válidos.
        """
        # TODO E13: implementar `RepositorioEquipo._mapear`
        return Equipo.crear(
            prefijo=fila["tipo"],
            nombre=fila["nombre"],
            precio_base=fila["precio_base"],
            valor=fila["atributo"],
            clave=fila["clave"],
        )
        #raise NotImplementedError

    # EXT.02: consulta de referencias del equipo.
    def tiene_rentas(self, clave: str) -> bool:
        """Indica si el equipo está asociado a líneas de renta."""
        fila = self._con.execute(
            "SELECT 1 FROM lineas WHERE equipo = ? LIMIT 1",
            (clave,),
        ).fetchone()

        return fila is not None

    # EXT.02: eliminación de equipos.
    def eliminar(self, clave: str) -> None:
        """Elimina un equipo que no tiene rentas asociadas.

        Raises:
            ValueError: Si el equipo está asociado a una renta.
            KeyError: Si el equipo no existe.
        """
        with transaccion(self._con) as con:
            if self.tiene_rentas(clave):
                raise ValueError(
                    "No se puede eliminar un equipo asociado a rentas"
                )

            cursor = con.execute(
                "DELETE FROM equipos WHERE clave = ?",
                (clave,),
            )

            if cursor.rowcount == 0:
                raise KeyError(clave)

class RepositorioProductora(Repositorio[Productora]):
    """Persistencia de productoras."""

    def guardar(self, objeto: Productora) -> None:
        """Inserta o actualiza una productora en SQLite.

        Args:
            objeto: Productora que se desea persistir.

        Raises:
            ValueError: Si el correo pertenece a otra productora.
            sqlite3.Error: Si falla la operación de persistencia.
        """
        # TODO E13: implementar `RepositorioProductora.guardar`
        # EXT.06: control de correos duplicados.
        try:
            with transaccion(self._con) as con:
                con.execute(
                    "INSERT INTO productoras (clave, nombre, correo, nivel) "
                    "VALUES (?, ?, ?, ?) "
                    "ON CONFLICT(clave) DO UPDATE SET "
                    "nombre = excluded.nombre, "
                    "correo = excluded.correo, "
                    "nivel = excluded.nivel",
                    (
                        objeto.clave,
                        objeto.nombre,
                        objeto.correo,
                        str(objeto.nivel),
                    ),
                )
        except sqlite3.IntegrityError as error:
            if (
                    error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE
                    and "productoras.correo" in str(error)
            ):
                raise ValueError(
                    "El correo ya pertenece a otra productora"
                ) from error
            raise
        # raise NotImplementedError

    def obtener(self, clave: str) -> Productora | None:
        """Recupera una productora de SQLite mediante su clave.

        Args:
            clave: Identificador único de la productora.

        Returns:
            Productora reconstruida o None si no existe.

        Raises:
            sqlite3.Error: Si falla la consulta.
        """
        # TODO E13: implementar `RepositorioProductora.obtener`
        fila = self._con.execute(
            "SELECT * FROM productoras WHERE clave = ?",
            (clave,),
        ).fetchone()

        return self._mapear(fila) if fila is not None else None
        #raise NotImplementedError

    def todos(self) -> list[Productora]:
        """Recupera todas las productoras almacenadas en SQLite.

        Returns:
            Lista de productoras reconstruidas y ordenadas por clave.
            Lista vacía si no existen registros.

        Raises:
            sqlite3.Error: Si falla la consulta.
        """
        # TODO E13: implementar `RepositorioProductora.todos`
        filas = self._con.execute(
            "SELECT * FROM productoras ORDER BY clave"
        ).fetchall()

        return [self._mapear(fila) for fila in filas]
        #raise NotImplementedError

    def _mapear(self, fila: sqlite3.Row) -> Productora:
        """Reconstruye una productora desde un registro de SQLite.

        Args:
            fila: Registro con los atributos de la productora.

        Returns:
            Productora con su clave original y nivel Singleton.

        Raises:
            ValueError: Si los datos almacenados no son válidos.
        """
        # TODO E13: implementar `RepositorioProductora._mapear`
        return Productora(
            nombre=fila["nombre"],
            correo=fila["correo"],
            nivel=Nivel.desde_nombre(fila["nivel"]),
            clave=fila["clave"],
        )
        #raise NotImplementedError

    # EXT.03: consulta de referencias de la productora.
    def tiene_rentas(self, clave: str) -> bool:
        """Indica si la productora tiene rentas asociadas."""
        fila = self._con.execute(
            "SELECT 1 FROM rentas WHERE productora = ? LIMIT 1",
            (clave,),
        ).fetchone()

        return fila is not None

    # EXT.03: eliminación de productoras.
    def eliminar(self, clave: str) -> None:
        """Elimina una productora sin rentas asociadas.

        Raises:
            ValueError: Si existen rentas asociadas.
            KeyError: Si la productora no existe.
        """
        with transaccion(self._con) as con:
            if self.tiene_rentas(clave):
                raise ValueError(
                    "No se puede eliminar una productora "
                    "con rentas asociadas"
                )

            cursor = con.execute(
                "DELETE FROM productoras WHERE clave = ?",
                (clave,),
            )

            if cursor.rowcount == 0:
                raise KeyError(clave)

class RepositorioRenta(Repositorio[Renta]):
    """Persistencia de rentas y sus líneas (composición)."""

    def __init__(
        self,
        con: sqlite3.Connection,
        repo_equipos: RepositorioEquipo,
        repo_productoras: RepositorioProductora,
    ) -> None:
        """Inicializa el repositorio de rentas.

        Args:
            con: Conexión activa a la base de datos SQLite.
            repo_equipos: Repositorio para recuperar los equipos.
            repo_productoras: Repositorio para recuperar las productoras.
        """
        super().__init__(con)
        self._repo_equipos = repo_equipos
        self._repo_productoras = repo_productoras

    def guardar(self, objeto: Renta) -> None:
        """Persiste una renta y reemplaza sus líneas de forma atómica.

        Args:
            objeto: Renta que se desea almacenar o actualizar.

        Raises:
            sqlite3.Error: Si falla alguna operación de persistencia.
        """
        # TODO E13: implementar `RepositorioRenta.guardar`
        with transaccion(self._con) as con:
            con.execute(
                "INSERT INTO rentas "
                "(clave, productora, fecha, estado, alertada) "
                "VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT(clave) DO UPDATE SET "
                "productora = excluded.productora, "
                "fecha = excluded.fecha, "
                "estado = excluded.estado, "
                "alertada = excluded.alertada",
                (
                    objeto.clave,
                    objeto.productora.clave,
                    objeto.fecha.isoformat(),
                    objeto.estado,
                    int(objeto.alertada),
                ),
            )

            con.execute(
                "DELETE FROM lineas WHERE renta = ?",
                (objeto.clave,),
            )

            con.executemany(
                "INSERT INTO lineas (renta, equipo, dias) "
                "VALUES (?, ?, ?)",
                [
                    (objeto.clave, linea.equipo.clave, linea.dias)
                    for linea in objeto.lineas
                ],
            )
        #raise NotImplementedError

    # EXT.04: eliminación controlada de rentas.
    def eliminar(self, clave: str) -> None:
        """Elimina una renta abierta que no contiene líneas.

        Args:
            clave: Identificador de la renta.

        Raises:
            KeyError: Si la renta no existe.
            ValueError: Si la renta no está abierta o tiene líneas.
        """
        with transaccion(self._con) as con:
            renta = self.obtener(clave)

            if renta is None:
                raise KeyError(clave)

            if renta.estado != Renta.ABIERTA:
                raise ValueError(
                    "Solo se pueden eliminar rentas abiertas"
                )

            if renta.lineas:
                raise ValueError(
                    "No se puede eliminar una renta con lineas"
                )

            con.execute(
                "DELETE FROM rentas WHERE clave = ?",
                (clave,),
            )

    def obtener(self, clave: str) -> Renta | None:
        """Recupera una renta de SQLite mediante su clave.

        Args:
            clave: Identificador único de la renta.

        Returns:
            Renta reconstruida con sus líneas o None si no existe.

        Raises:
            sqlite3.Error: Si falla la consulta.
        """
        # TODO E13: implementar `RepositorioRenta.obtener`
        fila = self._con.execute(
            "SELECT * FROM rentas WHERE clave = ?",
            (clave,),
        ).fetchone()

        return self._mapear(fila) if fila is not None else None
        #raise NotImplementedError

    def todos(self) -> list[Renta]:
        """Recupera todas las rentas almacenadas en SQLite.

        Returns:
            Lista de rentas reconstruidas con sus líneas,
            ordenadas por clave. Lista vacía si no existen registros.
        Raises:
        sqlite3.Error: Si falla la consulta.
        """
        # TODO E13: implementar `RepositorioRenta.todos`
        filas = self._con.execute(
            "SELECT * FROM rentas ORDER BY clave"
        ).fetchall()
        return [self._mapear(fila) for fila in filas]
        #raise NotImplementedError

    def _mapear(self, fila: sqlite3.Row) -> Renta:
        """Reconstruye una renta y su composición desde SQLite.

        Args:
            fila: Registro de la renta almacenada.

        Returns:
            Renta reconstruida con su productora, estado,
            fecha, indicador de alerta y líneas originales.

        Raises:
            ValueError: Si alguna referencia del dominio no existe.
            sqlite3.Error: Si falla alguna consulta.
        """
        # TODO E13: implementar `RepositorioRenta._mapear`
        productora = self._repo_productoras.obtener(fila["productora"])

        if productora is None:
            raise ValueError("Productora de la renta inexistente")

        renta = Renta(
            productora=productora,
            fecha=date.fromisoformat(fila["fecha"]),
            clave=fila["clave"],
            estado=fila["estado"],
            alertada=bool(fila["alertada"]),
        )

        lineas = self._con.execute(
            "SELECT equipo, dias FROM lineas "
            "WHERE renta = ? ORDER BY id",
            (renta.clave,),
        ).fetchall()

        for linea in lineas:
            equipo = self._repo_equipos.obtener(linea["equipo"])

            if equipo is None:
                raise ValueError("Equipo de la linea inexistente")

            renta._restaurar_linea(equipo, linea["dias"])

        return renta
        #raise NotImplementedError

# EXT.01.2: repositorio del historial de eventos.
class RepositorioEvento:
        """Gestiona el almacenamiento y consulta de eventos históricos."""

        def __init__(self, con: sqlite3.Connection) -> None:
            """Inicializa el repositorio con una conexión activa."""
            self._con = con

        def guardar(self, evento: str, detalle: str) -> None:
            """Registra un evento con su fecha y hora de ocurrencia.

            Args:
                evento: Tipo de evento generado.
                detalle: Descripción de la operación realizada.
            """
            fecha_hora = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

            with transaccion(self._con) as con:
                con.execute(
                    "INSERT INTO eventos "
                    "(fecha_hora, evento, detalle) "
                    "VALUES (?, ?, ?)",
                    (fecha_hora, evento, detalle),
                )

        def todos(self) -> list[tuple[str, str, str]]:
            """Recupera el historial de eventos en orden de registro.

            Returns:
                Lista de tuplas con fecha, evento y detalle.
            """
            filas = self._con.execute(
                "SELECT fecha_hora, evento, detalle "
                "FROM eventos ORDER BY id"
            ).fetchall()

            return [
                (
                    str(fila["fecha_hora"]),
                    str(fila["evento"]),
                    str(fila["detalle"]),
                )
                for fila in filas
            ]
