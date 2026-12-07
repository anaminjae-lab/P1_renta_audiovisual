"""Capa de aplicación: puerto único entre la UI y el servicio.

La UI (escritorio o web) SÓLO importa este módulo: recibe y entrega tipos
simples (``str``, ``int``, ``float``, ``dict``) y nunca toca ``sqlite3``.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, timedelta

from ..eventos.oyentes import OyenteCola
from ..modelo.actor import Nivel, Productora
from ..modelo.elemento import Equipo
from ..servicio.servicio import ServicioRentas

Fila = dict[str, str]

TIPOS: dict[str, str] = {
    "CAM": "Camara (resolucion_mp)",
    "ILU": "Iluminacion (potencia_w)",
    "AUD": "Audio (canales)",
}
ESTADOS: tuple[str, ...] = ("ABIERTA", "EN_CURSO", "CERRADA", "CANCELADA")


class Controlador:
    """Adaptador de la UI: traduce eventos de interfaz a casos de uso."""

    def __init__(self, servicio: ServicioRentas) -> None:
        """Inicializa el controlador asociado al servicio de rentas."""
        self._s = servicio
        self.eventos = OyenteCola()
        servicio.suscribir(self.eventos)

    def equipos(self) -> list[Fila]:
        """Consulta los equipos registrados en el catálogo.

        Returns:
            Lista de filas con los datos de los equipos para
            su presentación en la interfaz de usuario.
        """
        return [
            {
                "clave": e.clave,
                "tipo": e.tipo,
                "nombre": e.nombre,
                "precio": f"{e.precio_base:.2f}",
                "atributo": str(e.valor_atributo()),
            }
            for e in self._s.catalogo.ordenados("clave")
        ]

    def productoras(self) -> list[Fila]:
        """Consulta las productoras registradas en el sistema.

        Returns:
            Lista de filas con los datos de las productoras.
        """
        return [
            {"clave": a.clave, "nombre": a.nombre, "correo": a.correo, "nivel": str(a.nivel)}
            for a in self._s.productoras()
        ]

    def rentas(self) -> list[Fila]:
        """Consulta las rentas registradas mediante el servicio.

        Returns:
            Lista de filas con la clave, productora, fecha,
            estado, cantidad de líneas y total de cada renta.
        """
        return [
            {
                "clave": t.clave,
                "productora": t.productora.nombre,
                "fecha": t.fecha.isoformat(),
                "estado": t.estado,
                "lineas": str(len(t.lineas)),
                "total": f"{t.total():.2f}",
            }
            for t in self._s.rentas()
        ]

    def alta_equipo(self, tipo: str, nombre: str, precio: float, valor: int) -> str:
        """Crea y registra un equipo audiovisual.

        Args:
            tipo: Tipo de equipo audiovisual.
            nombre: Nombre del equipo.
            precio: Precio base del equipo.
            valor: Valor del atributo específico del subtipo.

        Returns:
            Clave del equipo registrado.
        """
        e = Equipo.crear(tipo, nombre, precio, valor)
        self._s.registrar_equipo(e)
        return e.clave

    # EXT.02: modificación de equipos desde la interfaz.
    def modificar_equipo(
        self,
        clave: str,
        nombre: str,
        precio: float,
        valor: int,
    ) -> None:
        """Delega la modificación de un equipo al servicio."""
        self._s.modificar_equipo(
            clave,
            nombre,
            precio,
            valor,
        )

    # EXT.02: eliminación de equipos desde la interfaz.
    def eliminar_equipo(self, clave: str) -> None:
        """Delega la eliminación de un equipo al servicio."""
        self._s.eliminar_equipo(clave)

    def alta_productora(self, nombre: str, correo: str, nivel: str) -> str:
        """Crea y registra una productora mediante el servicio.

        Args:
            nombre: Nombre de la productora.
            correo: Correo electrónico de contacto.
            nivel: Nombre del nivel de la productora.

        Returns:
            Clave de la productora registrada.
        """
        a = Productora(nombre, correo, Nivel.desde_nombre(nivel))
        self._s.registrar_productora(a)
        return a.clave

    # EXT.03: modificación desde la interfaz.
    def modificar_productora(
        self,
        clave: str,
        nombre: str,
        correo: str,
        nivel: str,
    ) -> None:
        """Delega la modificación de una productora al servicio."""
        self._s.modificar_productora(
            clave,
            nombre,
            correo,
            Nivel.desde_nombre(nivel),
        )

    # EXT.03: eliminación desde la interfaz.
    def eliminar_productora(self, clave: str) -> None:
        """Delega la eliminación de una productora al servicio."""
        self._s.eliminar_productora(clave)

    def abrir(self, clave_productora: str) -> str:
        """Abre una renta asociada a una productora.

        Args:
            clave_productora: Clave de la productora registrada.

        Returns:
            Clave de la renta abierta.
        """
        return self._s.abrir(clave_productora).clave

    # EXT.04: modificación de rentas desde la interfaz.
    def modificar_renta(
        self,
        clave: str,
        clave_productora: str,
    ) -> None:
        """Delega la modificación de una renta al servicio."""
        self._s.modificar_renta(clave, clave_productora)

    # EXT.04: eliminación de rentas desde la interfaz.
    def eliminar_renta(self, clave: str) -> None:
        """Delega la eliminación de una renta al servicio."""
        self._s.eliminar_renta(clave)

    def agregar(self, clave_renta: str, clave_equipo: str, dias: int) -> None:
        """Agrega una línea de equipo a una renta.

        Args:
            clave_renta: Clave de la renta.
            clave_equipo: Clave del equipo audiovisual.
            dias: Cantidad de días de alquiler.
        """
        self._s.agregar_linea(clave_renta, clave_equipo, dias)

    # EXT.05: consulta de líneas para la interfaz.
    def lineas(self, clave_renta: str) -> list[Fila]:
        """Devuelve las líneas de una renta en formato tabular."""
        return [
            {
                "indice": str(indice),
                "equipo": linea.equipo.clave,
                "nombre": linea.equipo.nombre,
                "dias": str(linea.dias),
                "importe": f"{linea.importe():.2f}",
            }
            for indice, linea in enumerate(
                self._s.lineas_renta(clave_renta)
            )
        ]

    # EXT.05: modificación de líneas desde la interfaz.
    def modificar_linea(
        self,
        clave_renta: str,
        indice: int,
        clave_equipo: str,
        dias: int,
    ) -> None:
        """Delega la modificación de una línea al servicio."""
        self._s.modificar_linea(
            clave_renta,
            indice,
            clave_equipo,
            dias,
        )

    # EXT.05: eliminación de líneas desde la interfaz.
    def eliminar_linea(
        self,
        clave_renta: str,
        indice: int,
    ) -> None:
        """Delega la eliminación de una línea al servicio."""
        self._s.eliminar_linea(clave_renta, indice)

    def cambiar(self, clave_renta: str, estado: str) -> None:
        """Solicita un cambio de estado de una renta.

        Args:
            clave_renta: Clave de la renta.
            estado: Nuevo estado solicitado.
        """
        self._s.cambiar_estado(clave_renta, estado)

    def revisar(self) -> tuple[int, int]:
        """Solicita la revisión de rentas mediante el servicio.

        Returns:
            Tupla con la cantidad de rentas canceladas y
            alertas emitidas, respectivamente.
        """
        return self._s.revisar()
    # EXT.01.4: consulta del historial persistente.
    def historial_eventos(self) -> list[Fila]:
        """Devuelve el historial de eventos para la interfaz.

        Returns:
            Lista de diccionarios con fecha, evento y detalle.
        """
        return [
            {
                "fecha_hora": fecha_hora,
                "evento": evento,
                "detalle": detalle,
            }
            for fecha_hora, evento, detalle
            in self._s.historial_eventos()
        ]

    # EXT.07.02 - Formato legible de reportes
    def reportes(self) -> dict[str, str]:
        """Consulta y formatea los reportes del sistema.

        Returns:
            Diccionario con los resultados de los reportes
            en un formato legible para la interfaz gráfica.
        """
        estados = self._s.conteo_por_estado()
        ingresos = self._s.ingresos_por_tipo()
        top = self._s.top_equipos()

        tipos = {
            "CAM": "Cámaras",
            "ILU": "Iluminación",
            "AUD": "Audio",
        }

        nombres = {
            equipo["clave"]: equipo["nombre"]
            for equipo in self.equipos()
        }

        conteo_texto = "\n".join(
            f"{estado.replace('_', ' ').capitalize()}: {cantidad}"
            for estado, cantidad in estados.items()
        )

        ingresos_texto = "\n".join(
            f"{tipos.get(tipo, tipo)}: ${importe:,.2f} MXN"
            for tipo, importe in ingresos.items()
        )

        top_texto = "\n".join(
            f"{clave} - {nombres.get(clave, clave)}: {dias} días"
            for clave, dias in top
        )

        return {
            "Conteo por estado": conteo_texto or "Sin rentas",
            "Ingresos por tipo": ingresos_texto or "Sin ingresos",
            "Top equipos": top_texto or "Sin equipos rentados",
            "Ticket promedio": (
                f"${self._s.ticket_promedio():,.2f} MXN"
            ),
        }

    def pendientes(self) -> list[str]:
        """Eventos acumulados por otros hilos (se consumen en el hilo de la UI)."""
        return [f"{e}: {d}" for e, d in self.eventos.pendientes()]


def poblar_demo(servicio: ServicioRentas) -> None:
    """Datos mínimos exigidos: 6 equipos, 3 productoras y 4 rentas (una por estado)."""
    if servicio.catalogo.todos():
        return
    ejemplos = [
        Equipo.crear("CAM", "Cámara RED Komodo", 1800.0, 60),
        Equipo.crear("CAM", "Cámara Sony FX3", 950.0, 12),
        Equipo.crear("ILU", "Panel LED Aputure", 400.0, 300),
        Equipo.crear("ILU", "Fresnel ARRI 1K", 350.0, 1000),
        Equipo.crear("AUD", "Consola Zoom F8", 600.0, 8),
        Equipo.crear("AUD", "Kit de lavalieres", 250.0, 4),
    ]
    for e in ejemplos:
        servicio.registrar_equipo(e)
    actores = [
        Productora.desde_texto("Cine Orizaba;cine0@ejemplo.mx;BASICO"),
        Productora.desde_texto("Producciones Pico;producciones1@ejemplo.mx;PLATA"),
        Productora.desde_texto("Estudio Citlaltépetl;estudio2@ejemplo.mx;ORO"),
    ]
    for a in actores:
        servicio.registrar_productora(a)
    abierta = servicio.abrir(actores[0].clave)
    servicio.agregar_linea(abierta.clave, ejemplos[0].clave, 1)
    en_curso = servicio.abrir(actores[1].clave)
    servicio.agregar_linea(en_curso.clave, ejemplos[2].clave, 2)
    servicio.cambiar_estado(en_curso.clave, "EN_CURSO")
    cerrada = servicio.abrir(actores[2].clave)
    servicio.agregar_linea(cerrada.clave, ejemplos[4].clave, 3)
    servicio.agregar_linea(cerrada.clave, ejemplos[1].clave, 1)
    servicio.cambiar_estado(cerrada.clave, "EN_CURSO")
    servicio.cambiar_estado(cerrada.clave, "CERRADA")
    cancelada = servicio.abrir(actores[0].clave)
    servicio.cambiar_estado(cancelada.clave, "CANCELADA")


def reloj_demo() -> date:
    """Reloj de ejemplo desplazado; útil para observar el monitor en la UI."""
    return date.today() + timedelta(days=ServicioRentas.PLAZO + 1)

# UI.03: gestión del ciclo de vida de la aplicación gráfica.
@contextmanager
def abrir_controlador(
    ruta_bd: str = "datos.db",
) -> Iterator[Controlador]:
    """Proporciona un controlador con el servicio y monitor activos.

    Args:
        ruta_bd: Ruta de la base de datos SQLite.

    Yields:
        Controlador conectado al servicio de rentas.

    Inicia el monitor después de suscribir el oyente de eventos.
    Al finalizar el contexto, el servicio detiene el monitor
    y cierra la conexión SQLite.
    """
    with ServicioRentas(ruta_bd) as servicio:
        controlador = Controlador(servicio)

        # UI.09.2: inicio automático del monitor de rentas.
        servicio.iniciar_monitor()

        yield controlador
