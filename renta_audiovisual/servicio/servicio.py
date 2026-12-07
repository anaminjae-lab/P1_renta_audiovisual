"""E15–E16 y E12. Fachada única del dominio Renta de equipo audiovisual.

Referencias: p23_contexto3.py (``__enter__``/``__exit__``), jerarquia13.py
(clase anidada ``Monitor``), thread07.py (hilo como clase), construccion09.py.
"""

import threading
from collections.abc import Callable
from datetime import date
from pathlib import Path
from types import TracebackType
from typing import ClassVar

from ..concurrencia.tarea import TareaPeriodica
from ..eventos.oyentes import Oyente
from ..modelo.actor import Nivel, Productora
from ..modelo.catalogo import Inventario
from ..modelo.elemento import Equipo
from ..modelo.transaccion import Renta
from ..persistencia import respaldo
from ..persistencia.conexion import abrir
from ..persistencia.repositorios import (
    RepositorioEquipo,
    RepositorioEvento,
    RepositorioProductora,
    RepositorioRenta,
)


class ServicioRentas:
    """Fachada: casos de uso, eventos, monitor y reportes."""

    PLAZO: ClassVar[int] = 3
    """Días máximos que una renta puede permanecer EN_CURSO."""

    class Monitor(TareaPeriodica):
        """Hilo vigilante: clase anidada con referencia explícita a su servicio."""

        def __init__(self, servicio: "ServicioRentas", periodo: float) -> None:
            """Inicializa el monitor con una referencia a su servicio.

            Args:
                servicio: Fachada responsable de revisar las rentas.
                periodo: Intervalo en segundos entre revisiones.
            """
            # TODO E12: implementar `ServicioRentas.Monitor.__init__`
            super().__init__(periodo, nombre="MonitorRentas")
            self._servicio: ServicioRentas = servicio
            #raise NotImplementedError

        def ejecutar(self) -> None:
            """Delega la revisión periódica de las rentas al servicio."""
            # TODO E12: implementar `ServicioRentas.Monitor.ejecutar`
            self._servicio.revisar()
            #raise NotImplementedError

    def __init__(
        self,
        ruta_bd: str = ":memory:",
        reloj: Callable[[], date] = date.today,
    ) -> None:
        """Inicializa la fachada del dominio y sus recursos en memoria.

        Args:
            ruta_bd: Ruta de la base de datos SQLite.
            reloj: Función que proporciona la fecha actual y permite
                realizar pruebas deterministas.

        La conexión y los repositorios se inicializan al entrar
        en el gestor de contexto.
        """
        self._ruta_bd = ruta_bd
        self._reloj = reloj
        self._oyentes: list[Oyente] = []
        self._candado = threading.Lock()
        self._monitor: ServicioRentas.Monitor | None = None
        self.catalogo = Inventario()

    # ---------------------------------------------------------------- ciclo de vida
    def __enter__(self) -> "ServicioRentas":
        """Abre la conexión e inicializa los repositorios del servicio.

        Recupera los equipos persistidos y reconstruye el inventario.

        Returns:
            La instancia activa del servicio.

        Raises:
            BaseException: Si falla la inicialización, después
                de cerrar la conexión.
        """
        # TODO E15: implementar `ServicioRentas.__enter__`
        self._con = abrir(self._ruta_bd)

        try:
            self._repo_equipos = RepositorioEquipo(self._con)
            self._repo_productoras = RepositorioProductora(self._con)
            # EXT.01.3: inicialización del repositorio de eventos.
            self._repo_eventos = RepositorioEvento(self._con)
            self._repo_rentas = RepositorioRenta(
                self._con,
                self._repo_equipos,
                self._repo_productoras,
            )

            self.catalogo = Inventario()
            self.catalogo.agregar(*self._repo_equipos.todos())

        except BaseException:
            self._con.close()
            raise

        return self
        #raise NotImplementedError

    def __exit__(
        self,
        tipo: type[BaseException] | None,
        valor: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        """Detiene el monitor y cierra la conexión SQLite.

        Args:
            tipo: Tipo de excepción producida, si existe.
            valor: Instancia de la excepción.
            traza: Traza de ejecución de la excepción.

        Las excepciones del bloque with no se suprimen.

        Raises:
            RuntimeError: Si el monitor continúa en ejecución.
        """
        # TODO E15: implementar `ServicioRentas.__exit__`
        self.detener_monitor()

        if self._monitor is not None and self._monitor.is_alive():
            raise RuntimeError("No se pudo detener el monitor.")

        self._con.close()
        #raise NotImplementedError

    # ---------------------------------------------------------------- eventos
    def suscribir(self, oyente: Oyente) -> None:
        """Registra un oyente para recibir los eventos del servicio.

        Args:
            oyente: Objeto que implementa el contrato Oyente.

        El registro se protege mediante el candado del servicio.
        """
        # TODO E15: implementar `ServicioRentas.suscribir`
        with self._candado:
            self._oyentes.append(oyente)
        #raise NotImplementedError

    def _emitir(self, evento: str, detalle: str) -> None:
        """Persiste un evento y lo distribuye entre los oyentes.

        Args:
            evento: Tipo de evento generado por el servicio.
            detalle: Información asociada al evento.

        Almacena el evento y obtiene una copia de los oyentes
        bajo sincronización. Las notificaciones se realizan
        fuera de la sección crítica.
        """
        # TODO E15: implementar `ServicioRentas._emitir`
        # EXT.01.3: persistencia del evento antes de notificar.
        with self._candado:
            self._repo_eventos.guardar(evento, detalle)
            oyentes = tuple(self._oyentes)

        for oyente in oyentes:
            oyente.notificar(evento, detalle)
        #raise NotImplementedError
    # EXT.01.3: consulta del historial persistente de eventos.
    def historial_eventos(self) -> list[tuple[str, str, str]]:
        """Recupera los eventos históricos almacenados en SQLite.

        Returns:
            Lista de tuplas con fecha, tipo y detalle del evento,
            ordenadas por su registro.
        """
        with self._candado:
            return self._repo_eventos.todos()

    # ---------------------------------------------------------------- casos de uso
    def registrar_equipo(self, equipo: Equipo) -> None:
        """Registra un equipo en el inventario y en SQLite.

        Args:
            equipo: Equipo que se desea incorporar al servicio.

        Raises:
            ValueError: Si la clave ya existe en el inventario.

        Emite un evento ALTA después de completar el registro.
        """
        # TODO E15: implementar `ServicioRentas.registrar_equipo`
        with self._candado:
            self.catalogo.agregar(equipo)

            try:
                self._repo_equipos.guardar(equipo)
            except Exception:
                self.catalogo.quitar(equipo.clave)
                raise

        self._emitir("ALTA", equipo.clave)
        #raise NotImplementedError

    # EXT.02: modificación de equipos.
    def modificar_equipo(
        self,
        clave: str,
        nombre: str,
        precio: float,
        valor: int,
    ) -> None:
        """Modifica un equipo conservando su clave y subtipo.

        Protege las tarifas de los equipos asociados a rentas
        y reutiliza las validaciones del modelo.
        """
        with self._candado:
            anterior = self.catalogo.obtener(clave)

            if self._repo_equipos.tiene_rentas(clave):
                if (
                    precio != anterior.precio_base
                    or valor != anterior.valor_atributo()
                ):
                    raise ValueError(
                        "No se puede modificar la tarifa "
                        "de un equipo asociado a rentas"
                    )

            nuevo = Equipo.crear(
                anterior.tipo,
                nombre,
                precio,
                valor,
                clave,
            )

            self._repo_equipos.guardar(nuevo)
            self.catalogo.quitar(clave)
            self.catalogo.agregar(nuevo)

        self._emitir("MODIFICACION", clave)

    # EXT.02: eliminación de equipos.
    def eliminar_equipo(self, clave: str) -> None:
        """Elimina un equipo sin rentas asociadas del sistema."""
        with self._candado:
            self.catalogo.obtener(clave)
            self._repo_equipos.eliminar(clave)
            self.catalogo.quitar(clave)

        self._emitir("ELIMINACION", clave)

    def registrar_productora(self, productora: Productora) -> None:
        """Registra una productora mediante el repositorio SQLite.

        Args:
            productora: Productora que se desea persistir.

        Raises:
            sqlite3.Error: Si falla la operación de persistencia.

        Protege la operación mediante el candado del servicio
        y emite un evento ALTA tras completar el registro.
        """
        # TODO E15: implementar `ServicioRentas.registrar_productora`
        with self._candado:
            self._repo_productoras.guardar(productora)
        self._emitir("ALTA", productora.clave)
        #raise NotImplementedError

    # EXT.03: modificación de productoras.
    def modificar_productora(
        self,
        clave: str,
        nombre: str,
        correo: str,
        nivel: Nivel,
    ) -> None:
        """Modifica una productora conservando su identidad.

        Protege los descuentos de las rentas existentes y
        reutiliza las validaciones originales del modelo.
        """
        with self._candado:
            anterior = self._repo_productoras.obtener(clave)

            if anterior is None:
                raise KeyError(clave)

            if self._repo_productoras.tiene_rentas(clave):
                if type(nivel) is not type(anterior.nivel):
                    raise ValueError(
                        "No se puede modificar el nivel de "
                        "una productora con rentas asociadas"
                    )

            nueva = Productora(
                nombre,
                correo,
                nivel,
                clave=clave,
            )

            self._repo_productoras.guardar(nueva)

        self._emitir("MODIFICACION", clave)

    # EXT.03: eliminación de productoras.
    def eliminar_productora(self, clave: str) -> None:
        """Elimina una productora sin rentas asociadas."""
        with self._candado:
            self._repo_productoras.eliminar(clave)

        self._emitir("ELIMINACION", clave)

    def productoras(self) -> list[Productora]:
        """Recupera todas las productoras registradas en SQLite.

        Returns:
            Lista de productoras ordenadas por clave.
            Lista vacía si no existen registros.

        Raises:
            sqlite3.Error: Si falla la consulta a la base de datos.

        Protege la consulta mediante el candado del servicio.
        """
        # TODO E15: implementar `ServicioRentas.productoras`
        with self._candado:
            return self._repo_productoras.todos()
        #raise NotImplementedError

    def abrir(self, clave_productora: str) -> Renta:
        """Abre y persiste una renta con la fecha del reloj inyectado.

        Args:
            clave_productora: Clave de la productora registrada.

        Returns:
            Renta creada en estado ABIERTA.

        Raises:
            ValueError: Si la productora no existe.
            qlite3.Error: Si falla la persistencia.

        Emite un evento ALTA después de guardar la renta.
        """
        # TODO E15: implementar `ServicioRentas.abrir`
        with self._candado:
            productora = self._repo_productoras.obtener(
                clave_productora
            )

            if productora is None:
                raise ValueError("Productora inexistente")

            renta = Renta(productora, self._reloj())
            self._repo_rentas.guardar(renta)

        self._emitir("ALTA", renta.clave)
        return renta
        #raise NotImplementedError

    # EXT.04: modificación de rentas.
    def modificar_renta(
        self,
        clave: str,
        clave_productora: str,
    ) -> None:
        """Modifica la productora asociada a una renta abierta.

        Conserva la identidad, fecha, estado y líneas de la renta.
        """
        with self._candado:
            renta = self._requerir(clave)

            productora = self._repo_productoras.obtener(
                clave_productora
            )

            if productora is None:
                raise KeyError(clave_productora)

            renta.cambiar_productora(productora)
            self._repo_rentas.guardar(renta)

        self._emitir("MODIFICACION", clave)

    # EXT.04: eliminación de rentas.
    def eliminar_renta(self, clave: str) -> None:
        """Elimina una renta abierta que no contiene líneas."""
        with self._candado:
            self._repo_rentas.eliminar(clave)

        self._emitir("ELIMINACION", clave)

    def agregar_linea(self, clave_renta: str, clave_equipo: str, dias: int) -> Renta:
        """Agrega una línea a una renta abierta y persiste los cambios.

        Args:
            clave_renta: Identificador de la renta.
            clave_equipo: Identificador del equipo audiovisual.
            dias: Cantidad de días de renta.

        Returns:
            Renta actualizada con la nueva línea.

        Raises:
            ValueError: Si la renta no existe, no está abierta
            o la cantidad de días no es válida.
            KeyError: Si el equipo no existe en el inventario.
            sqlite3.Error: Si falla la persistencia.

        Protege la operación mediante el candado del servicio
        y notifica a los oyentes después de persistir los cambios.
        """
        # TODO E15: implementar `ServicioRentas.agregar_linea`
        with self._candado:
            renta = self._requerir(clave_renta)
            equipo = self.catalogo.obtener(clave_equipo)

            renta.agregar(equipo, dias)
            self._repo_rentas.guardar(renta)

        self._emitir("LINEA", renta.clave)
        return renta
        #raise NotImplementedError

    # EXT.05: consulta de las líneas de una renta.
    def lineas_renta(self, clave: str) -> tuple[Renta.Linea, ...]:
        """Devuelve las líneas pertenecientes a una renta."""
        with self._candado:
            renta = self._requerir(clave)
            return renta.lineas

    # EXT.05: modificación de líneas.
    def modificar_linea(
        self,
        clave_renta: str,
        indice: int,
        clave_equipo: str,
        dias: int,
    ) -> None:
        """Modifica una línea de una renta abierta."""
        with self._candado:
            renta = self._requerir(clave_renta)
            equipo = self.catalogo.obtener(clave_equipo)

            renta.modificar_linea(indice, equipo, dias)
            self._repo_rentas.guardar(renta)

        self._emitir(
            "MODIFICACION",
            f"{clave_renta} - Linea {indice + 1}",
        )

    # EXT.05: eliminación de líneas.
    def eliminar_linea(
        self,
        clave_renta: str,
        indice: int,
    ) -> None:
        """Elimina una línea de una renta abierta."""
        with self._candado:
            renta = self._requerir(clave_renta)

            renta.eliminar_linea(indice)
            self._repo_rentas.guardar(renta)

        self._emitir(
            "ELIMINACION",
            f"{clave_renta} - Linea {indice + 1}",
        )

    def cambiar_estado(self, clave_renta: str, nuevo: str) -> Renta:
        """Cambia el estado de una renta y persiste la modificación.

        Args:
            clave_renta: Identificador de la renta.
            nuevo: Estado de destino.

        Returns:
            Renta con el estado actualizado.

        Raises:
            ValueError: Si la renta no existe, la transición
                no está permitida o faltan líneas para pasar
                al estado EN_CURSO.
            sqlite3.Error: Si falla la persistencia.

        Protege la operación mediante el candado del servicio
        y notifica a los oyentes después de persistir el cambio.
        """
        # TODO E15: implementar `ServicioRentas.cambiar_estado`
        with self._candado:
            renta = self._requerir(clave_renta)
            renta.cambiar_estado(nuevo)
            self._repo_rentas.guardar(renta)

        self._emitir("ESTADO", renta.clave)
        return renta
        #raise NotImplementedError

    def rentas(self, estado: str | None = None) -> list[Renta]:
        """Recupera las rentas almacenadas en SQLite.

        Args:
            estado: Estado por el cual se desea filtrar.
                Si es None, recupera todas las rentas.

        Returns:
            Lista de rentas ordenadas por clave.
            Lista vacía si no existen coincidencias.

        Protege la consulta mediante el candado del servicio.
        """
        # TODO E15: implementar `ServicioRentas.rentas`
        with self._candado:
            rentas = self._repo_rentas.todos()

            if estado is None:
                return rentas

            return [
                renta for renta in rentas
                if renta.estado == estado
            ]
        #raise NotImplementedError

    def _requerir(self, clave: str) -> Renta:
        """Recupera una renta existente mediante su clave.

        Args:
            clave: Identificador único de la renta.

        Returns:
            Renta reconstruida desde SQLite.

        Raises:
            ValueError: Si la renta no existe.
            sqlite3.Error: Si falla la consulta.

        El método que lo invoca debe mantener adquirido
        el candado del servicio.
        """
        # TODO E15: implementar `ServicioRentas._requerir`
        renta = self._repo_rentas.obtener(clave)

        if renta is None:
            raise ValueError("Renta inexistente")

        return renta
        #raise NotImplementedError

    # ---------------------------------------------------------------- monitor
    def revisar(self) -> tuple[int, int]:
        """Revisa las rentas y aplica las reglas del monitor.

        Cancela las rentas abiertas sin líneas con antigüedad
        mayor o igual a un día. Emite una única alerta para
        las rentas en curso que superan el plazo establecido.

        Returns:
            Tupla con la cantidad de rentas canceladas y
            alertas emitidas, respectivamente.
        """
        # TODO E12: implementar `ServicioRentas.revisar`
        canceladas = 0
        alertas = 0
        eventos: list[tuple[str,str]] = []

        with self._candado:
            hoy = self._reloj()

            for renta in self._repo_rentas.todos():
                antiguedad = renta.antiguedad(hoy)

                if (
                    renta.estado == Renta.ABIERTA
                    and not renta.lineas
                    and antiguedad >= 1
                ):
                    renta.cambiar_estado(Renta.CANCELADA)
                    self._repo_rentas.guardar(renta)
                    canceladas += 1
                    eventos.append(("CANCELACION", renta.clave))

                elif (
                    renta.estado == Renta.EN_CURSO
                    and antiguedad > self.PLAZO
                    and not renta.alertada
                ):
                    renta.alertada = True
                    self._repo_rentas.guardar(renta)
                    alertas += 1
                    eventos.append(("ALERTA", renta.clave))

        for evento, detalle in eventos:
            self._emitir(evento, detalle)

        return canceladas, alertas
        #raise NotImplementedError

    def iniciar_monitor(self, periodo: float = 60.0) -> None:
        """Inicia el monitor si no existe otro en ejecución.

        Args:
            periodo: Intervalo en segundos entre revisiones.
        """
        # TODO E12: implementar `ServicioRentas.iniciar_monitor`
        with self._candado:
            if self._monitor is not None and self._monitor.is_alive():
                return

            self._monitor = self.Monitor(self, periodo)
            self._monitor.start()
        #raise NotImplementedError

    def detener_monitor(self) -> None:
        """Detiene cooperativamente el monitor activo.

        Espera su finalización sin mantener adquirido el candado
        del servicio y libera la referencia al hilo terminado.
        """
        # TODO E12: implementar `ServicioRentas.detener_monitor`
        with self._candado:
            monitor = self._monitor

        if monitor is None:
            return

        monitor.detener()

        with self._candado:
            if self._monitor is monitor and not monitor.is_alive():
                self._monitor = None
        #raise NotImplementedError

    @property
    def monitor(self) -> "ServicioRentas.Monitor | None":
        """Devuelve el monitor asociado al servicio, si existe."""
        return self._monitor

    # ---------------------------------------------------------------- respaldo
    def respaldar(self, ruta: str | Path) -> int:
        """Genera un respaldo de todas las rentas del servicio.

        Delega la serialización al módulo de persistencia.

        Args:
            ruta: Ubicación del archivo de respaldo.

        Returns:
             Número de rentas respaldadas.

        Raises:
            OSError: Si no es posible escribir el archivo.
        """
        # TODO E14: implementar `ServicioRentas.respaldar`
        return respaldo.respaldar(ruta, self.rentas())
        #raise NotImplementedError

    # ---------------------------------------------------------------- reportes
    def conteo_por_estado(self) -> dict[str, int]:
        """Contabiliza las rentas agrupadas por estado.

        Returns:
            Diccionario con los cuatro estados posibles y
            la cantidad de rentas correspondiente a cada uno,
            incluyendo los estados sin rentas registradas.
        """
        # TODO E16: implementar `ServicioRentas.conteo_por_estado`
        conteo = {
            Renta.ABIERTA: 0,
            Renta.EN_CURSO: 0,
            Renta.CERRADA: 0,
            Renta.CANCELADA: 0,
        }

        for renta in self.rentas():
            conteo[renta.estado] += 1

        return conteo
        #raise NotImplementedError

    def ingresos_por_tipo(self) -> dict[str, float]:
        """Calcula los ingresos de rentas cerradas por tipo de equipo.

        Aplica proporcionalmente el descuento correspondiente
        al nivel de la productora sobre el importe de cada línea.

         Returns:
             Diccionario con los tipos de equipo y sus ingresos
             acumulados en MXN, después del descuento y sin IVA.
        """
        # TODO E16: implementar `ServicioRentas.ingresos_por_tipo`
        ingresos: dict[str, float] = {}

        for renta in self.rentas(Renta.CERRADA):
            factor = 1.0 - renta.productora.descuento()

            for linea in renta.lineas:
                tipo = linea.equipo.tipo
                importe = linea.importe() * factor
                ingresos[tipo] = ingresos.get(tipo, 0.0) + importe

        return ingresos
        #raise NotImplementedError

    def top_equipos(self, n: int = 3) -> list[tuple[str, int]]:
        """Obtiene los equipos con mayor cantidad de días acumulados.

        Args:
            n: Cantidad máxima de equipos que se desea obtener.

        Returns:
            Lista de tuplas con la clave del equipo y sus días
            acumulados, ordenada de mayor a menor utilización.
        """
        # TODO E16: implementar `ServicioRentas.top_equipos`
        usos: dict[str, int] = {}

        for renta in self.rentas():
            for linea in renta.lineas:
                clave = linea.equipo.clave
                usos[clave] = usos.get(clave, 0) + linea.dias

        return sorted(
            usos.items(),
            key=lambda elemento: elemento[1],
            reverse=True,
        )[:n]
        #raise NotImplementedError

    def ticket_promedio(self) -> float:
        """Calcula el importe promedio de las rentas cerradas.

        Considera el total de cada renta después de aplicar
        el descuento correspondiente a la productora.

        Returns:
            Importe promedio en MXN, sin IVA.
            Devuelve 0.0 si no existen rentas cerradas.
        """
        # TODO E16: implementar `ServicioRentas.ticket_promedio`
        cerradas = self.rentas(Renta.CERRADA)

        if not cerradas:
            return 0.0

        return sum(renta.total() for renta in cerradas) / len(cerradas)
        #raise NotImplementedError
