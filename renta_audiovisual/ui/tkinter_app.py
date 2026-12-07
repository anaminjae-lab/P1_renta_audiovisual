"""Interfaz gráfica de escritorio para la renta de equipo audiovisual."""

import tkinter as tk
from tkinter import messagebox, ttk

from ..app.controlador import TIPOS, Controlador, abrir_controlador


# UI.02: ventana principal de la aplicación.
class VentanaPrincipal(tk.Tk):
    """Ventana principal del sistema de renta de equipo audiovisual."""

    def __init__(self, controlador: Controlador) -> None:
        """Inicializa la ventana y sus componentes gráficos.

        Args:
            controlador: Puerto de acceso a los casos de uso
                del sistema de renta audiovisual.
        """
        super().__init__()

        # UI.03: integración del controlador.
        self._controlador = controlador

        self.title("Sistema de renta de equipo audiovisual")
        self.geometry("1200x750")
        self.minsize(1000, 650)

        # UI.09.1: identificador del sondeo periódico.
        self._id_sondeo: str | None = None

        self._crear_componentes()

        self._sondear_eventos()

    def _crear_componentes(self) -> None:
        """Construye el encabezado y los paneles de navegación."""
        encabezado = ttk.Label(
            self,
            text="Sistema de renta de equipo audiovisual",
            font=("Segoe UI", 20, "bold"),
        )
        encabezado.pack(pady=20)

        self._pestanas = ttk.Notebook(self)
        self._pestanas.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10,
        )

        # UI.04: referencias a los paneles de navegación.
        self._paneles: dict[str, ttk.Frame] = {}

        for nombre in (
                "Equipos",
                "Productoras",
                "Rentas",
                "Reportes",
                "Eventos",
        ):
            panel = ttk.Frame(self._pestanas)
            self._pestanas.add(panel, text=nombre)
            self._paneles[nombre] = panel

        self._crear_panel_equipos()
        self._crear_panel_productoras()
        self._crear_panel_rentas()
        self._crear_panel_reportes()
        self._crear_panel_eventos()

    # UI.04: tabla de consulta de equipos.
    def _crear_panel_equipos(self) -> None:
        """Construye el panel de consulta del inventario."""
        panel = self._paneles["Equipos"]

        ttk.Label(
            panel,
            text="Inventario de equipos audiovisuales",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=15)

        ttk.Button(
            panel,
            text="Actualizar inventario",
            command=self._actualizar_equipos,
        ).pack(pady=5)

        self._crear_formulario_equipo(panel)
        contenedor = ttk.Frame(panel)
        contenedor.pack(fill="both", expand=True, padx=15, pady=15)

        columnas = ("clave", "tipo", "nombre", "precio", "atributo")

        self._tabla_equipos = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            selectmode="browse",
        )

        encabezados = (
            ("clave", "Clave", 110),
            ("tipo", "Tipo", 90),
            ("nombre", "Nombre del equipo", 280),
            ("precio", "Precio base (MXN)", 150),
            ("atributo", "Atributo", 100),
        )

        for columna, titulo, ancho in encabezados:
            self._tabla_equipos.heading(columna, text=titulo)
            self._tabla_equipos.column(
                columna,
                width=ancho,
                anchor="center",
            )

        barra = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self._tabla_equipos.yview,
        )

        self._tabla_equipos.configure(yscrollcommand=barra.set)

        barra.pack(side="right", fill="y")
        self._tabla_equipos.pack(side="left", fill="both", expand=True)
        # EXT.02: carga del equipo seleccionado.
        self._tabla_equipos.bind(
            "<<TreeviewSelect>>",
            self._seleccionar_equipo,
        )
        self._actualizar_equipos()

    # UI.04: consulta mediante el controlador.
    def _actualizar_equipos(self) -> None:
        """Actualiza la tabla con los equipos del controlador."""
        for elemento in self._tabla_equipos.get_children():
            self._tabla_equipos.delete(elemento)

        for equipo in self._controlador.equipos():
            self._tabla_equipos.insert(
                "",
                "end",
                values=(
                    equipo["clave"],
                    equipo["tipo"],
                    equipo["nombre"],
                    equipo["precio"],
                    equipo["atributo"],
                ),
            )

    # UI.05: formulario de registro de equipos.
    def _crear_formulario_equipo(self, panel: ttk.Frame) -> None:
        """Construye el formulario de alta de equipos.

        Args:
            panel: Contenedor del inventario de equipos.
        """
        formulario = ttk.LabelFrame(
            panel,
            text="Registrar nuevo equipo",
        )
        formulario.pack(fill="x", padx=15, pady=10)

        self._tipo_equipo = tk.StringVar(value="CAM")
        self._nombre_equipo = tk.StringVar()
        self._precio_equipo = tk.StringVar()
        self._valor_equipo = tk.StringVar()

        ttk.Label(formulario, text="Tipo:").grid(
            row=0, column=0, padx=8, pady=8
        )

        ttk.Combobox(
            formulario,
            textvariable=self._tipo_equipo,
            values=tuple(TIPOS),
            state="readonly",
            width=8,
        ).grid(row=1, column=0, padx=8, pady=8)

        campos = (
            ("Nombre", self._nombre_equipo, 30),
            ("Precio base", self._precio_equipo, 15),
            ("Atributo", self._valor_equipo, 12),
        )

        for columna, (titulo, variable, ancho) in enumerate(
            campos, start=1
        ):
            ttk.Label(formulario, text=titulo).grid(
                row=0, column=columna, padx=8, pady=8
            )
            ttk.Entry(
                formulario,
                textvariable=variable,
                width=ancho,
            ).grid(row=1, column=columna, padx=8, pady=8)

        ttk.Button(
            formulario,
            text="Registrar equipo",
            command=self._registrar_equipo,
        ).grid(row=1, column=4, padx=10, pady=8)

        # EXT.02: botones de administración de equipos.
        ttk.Button(
            formulario,
            text="Modificar",
            command=self._modificar_equipo,
        ).grid(row=3, column=1, padx=8, pady=8)

        ttk.Button(
            formulario,
            text="Eliminar",
            command=self._eliminar_equipo,
        ).grid(row=3, column=2, padx=8, pady=8)

        ttk.Label(
            formulario,
            text=(
                "CAM: resolución (MP) | "
                "ILU: potencia (W) | "
                "AUD: canales"
            ),
        ).grid(
            row=2,
            column=0,
            columnspan=5,
            padx=8,
            pady=8,
        )

    # UI.05: alta mediante el controlador.
    def _registrar_equipo(self) -> None:
        """Registra un equipo y actualiza el inventario.

        Convierte los datos del formulario y delega las
        validaciones del dominio al controlador.
        """
        try:
            clave = self._controlador.alta_equipo(
                self._tipo_equipo.get(),
                self._nombre_equipo.get(),
                float(self._precio_equipo.get()),
                int(self._valor_equipo.get()),
            )
        except ValueError as error:
            messagebox.showerror(
                "Datos incorrectos",
                str(error),
                parent=self,
            )
            return

        self._nombre_equipo.set("")
        self._precio_equipo.set("")
        self._valor_equipo.set("")

        self._actualizar_equipos()

        messagebox.showinfo(
            "Registro exitoso",
            f"Equipo registrado: {clave}",
            parent=self,
        )
    # EXT.02: recuperación de la selección.
    def _clave_equipo_seleccionado(self) -> str:
        """Recupera la clave del equipo seleccionado."""
        seleccion = self._tabla_equipos.selection()

        if not seleccion:
            raise ValueError("Selecciona un equipo de la tabla")

        valores = self._tabla_equipos.item(
            seleccion[0], "values"
        )

        return str(valores[0])

    # EXT.02: carga de datos en el formulario.
    def _seleccionar_equipo(self, evento: tk.Event) -> None:
        """Carga los datos del equipo seleccionado."""
        seleccion = self._tabla_equipos.selection()

        if not seleccion:
            return

        valores = self._tabla_equipos.item(
            seleccion[0], "values"
        )

        self._tipo_equipo.set(str(valores[1]))
        self._nombre_equipo.set(str(valores[2]))
        self._precio_equipo.set(str(valores[3]))
        self._valor_equipo.set(str(valores[4]))

    # EXT.02: modificación mediante el controlador.
    def _modificar_equipo(self) -> None:
        """Modifica el equipo seleccionado y actualiza la tabla."""
        try:
            clave = self._clave_equipo_seleccionado()

            self._controlador.modificar_equipo(
                clave,
                self._nombre_equipo.get(),
                float(self._precio_equipo.get()),
                int(self._valor_equipo.get()),
            )

        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "No se pudo modificar",
                str(error),
                parent=self,
            )
            return

        self._actualizar_equipos()

        messagebox.showinfo(
            "Modificación exitosa",
            f"Equipo actualizado: {clave}",
            parent=self,
        )

    # EXT.02: eliminación mediante el controlador.
    def _eliminar_equipo(self) -> None:
        """Solicita confirmación y elimina el equipo seleccionado."""
        try:
            clave = self._clave_equipo_seleccionado()

            if not messagebox.askyesno(
                "Confirmar eliminación",
                f"¿Deseas eliminar el equipo {clave}?",
                parent=self,
            ):
                return

            self._controlador.eliminar_equipo(clave)

        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "No se pudo eliminar",
                str(error),
                parent=self,
            )
            return

        self._nombre_equipo.set("")
        self._precio_equipo.set("")
        self._valor_equipo.set("")

        self._actualizar_equipos()

        messagebox.showinfo(
            "Eliminación exitosa",
            f"Equipo eliminado: {clave}",
            parent=self,
        )
    # UI.06: panel de consulta y registro de productoras.
    def _crear_panel_productoras(self) -> None:
        """Construye el formulario y la tabla de productoras."""
        panel = self._paneles["Productoras"]

        ttk.Label(
            panel,
            text="Administración de productoras",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=15)

        formulario = ttk.LabelFrame(
            panel,
            text="Registrar nueva productora",
        )
        formulario.pack(fill="x", padx=15, pady=10)

        self._nombre_productora = tk.StringVar()
        self._correo_productora = tk.StringVar()
        self._nivel_productora = tk.StringVar(value="BASICO")

        campos = (
            ("Nombre", self._nombre_productora, 30),
            ("Correo electrónico", self._correo_productora, 35),
        )

        for columna, (titulo, variable, ancho) in enumerate(campos):
            ttk.Label(formulario, text=titulo).grid(
                row=0, column=columna, padx=8, pady=8
            )
            ttk.Entry(
                formulario,
                textvariable=variable,
                width=ancho,
            ).grid(row=1, column=columna, padx=8, pady=8)

        ttk.Label(formulario, text="Nivel").grid(
            row=0, column=2, padx=8, pady=8
        )

        ttk.Combobox(
            formulario,
            textvariable=self._nivel_productora,
            values=("BASICO", "PLATA", "ORO"),
            state="readonly",
            width=12,
        ).grid(row=1, column=2, padx=8, pady=8)

        ttk.Button(
            formulario,
            text="Registrar productora",
            command=self._registrar_productora,
        ).grid(row=1, column=3, padx=10, pady=8)

        # EXT.03: botones de administración de productoras.
        ttk.Button(
            formulario,
            text="Modificar",
            command=self._modificar_productora,
        ).grid(row=2, column=1, padx=8, pady=8)

        ttk.Button(
            formulario,
            text="Eliminar",
            command=self._eliminar_productora,
        ).grid(row=2, column=2, padx=8, pady=8)

        ttk.Button(
            panel,
            text="Actualizar productoras",
            command=self._actualizar_productoras,
        ).pack(pady=5)

        contenedor = ttk.Frame(panel)
        contenedor.pack(fill="both", expand=True, padx=15, pady=15)

        columnas = ("clave", "nombre", "correo", "nivel")

        self._tabla_productoras = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            selectmode="browse",
        )

        encabezados = (
            ("clave", "Clave", 110),
            ("nombre", "Nombre de la productora", 250),
            ("correo", "Correo electrónico", 280),
            ("nivel", "Nivel", 120),
        )

        for identificador, titulo, ancho in encabezados:
            self._tabla_productoras.heading(
                identificador,
                text=titulo,
            )
            self._tabla_productoras.column(
                identificador,
                width=ancho,
                anchor="center",
            )

        barra = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self._tabla_productoras.yview,
        )

        self._tabla_productoras.configure(yscrollcommand=barra.set)

        barra.pack(side="right", fill="y")
        self._tabla_productoras.pack(
            side="left", fill="both", expand=True
        )

        # EXT.03: carga de la productora seleccionada.
        self._tabla_productoras.bind(
            "<<TreeviewSelect>>",
            self._seleccionar_productora,
        )

        self._actualizar_productoras()

    # UI.06: consulta de productoras mediante el controlador.
    def _actualizar_productoras(self) -> None:
        """Actualiza la tabla con las productoras registradas."""
        for elemento in self._tabla_productoras.get_children():
            self._tabla_productoras.delete(elemento)

        for productora in self._controlador.productoras():
            self._tabla_productoras.insert(
                "",
                "end",
                values=(
                    productora["clave"],
                    productora["nombre"],
                    productora["correo"],
                    productora["nivel"],
                ),
            )

    # UI.06: registro de productoras mediante el controlador.
    def _registrar_productora(self) -> None:
        """Registra una productora y actualiza la tabla."""
        try:
            clave = self._controlador.alta_productora(
                self._nombre_productora.get(),
                self._correo_productora.get(),
                self._nivel_productora.get(),
            )
        except ValueError as error:
            messagebox.showerror(
                "Datos incorrectos",
                str(error),
                parent=self,
            )
            return

        self._nombre_productora.set("")
        self._correo_productora.set("")
        self._nivel_productora.set("BASICO")

        self._actualizar_productoras()

        messagebox.showinfo(
            "Registro exitoso",
            f"Productora registrada: {clave}",
            parent=self,
        )

    # EXT.03: recuperación de la selección.
    def _clave_productora_seleccionada(self) -> str:
        """Recupera la clave de la productora seleccionada."""
        seleccion = self._tabla_productoras.selection()

        if not seleccion:
            raise ValueError(
                "Selecciona una productora de la tabla"
            )

        valores = self._tabla_productoras.item(
            seleccion[0], "values"
        )

        return str(valores[0])

    # EXT.03: carga de datos en el formulario.
    def _seleccionar_productora(self, evento: tk.Event) -> None:
        """Carga los datos de la productora seleccionada."""
        seleccion = self._tabla_productoras.selection()

        if not seleccion:
            return

        valores = self._tabla_productoras.item(
            seleccion[0], "values"
        )

        self._nombre_productora.set(str(valores[1]))
        self._correo_productora.set(str(valores[2]))
        self._nivel_productora.set(str(valores[3]))

    # EXT.03: modificación mediante el controlador.
    def _modificar_productora(self) -> None:
        """Modifica la productora seleccionada."""
        try:
            clave = self._clave_productora_seleccionada()

            self._controlador.modificar_productora(
                clave,
                self._nombre_productora.get(),
                self._correo_productora.get(),
                self._nivel_productora.get(),
            )

        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "No se pudo modificar",
                str(error),
                parent=self,
            )
            return

        self._actualizar_productoras()
        self._actualizar_rentas()

        messagebox.showinfo(
            "Modificación exitosa",
            f"Productora actualizada: {clave}",
            parent=self,
        )

    # EXT.03: eliminación mediante el controlador.
    def _eliminar_productora(self) -> None:
        """Solicita confirmación y elimina una productora."""
        try:
            clave = self._clave_productora_seleccionada()

            if not messagebox.askyesno(
                "Confirmar eliminación",
                f"¿Deseas eliminar la productora {clave}?",
                parent=self,
            ):
                return

            self._controlador.eliminar_productora(clave)

        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "No se pudo eliminar",
                str(error),
                parent=self,
            )
            return

        self._nombre_productora.set("")
        self._correo_productora.set("")
        self._nivel_productora.set("BASICO")

        self._actualizar_productoras()

        messagebox.showinfo(
            "Eliminación exitosa",
            f"Productora eliminada: {clave}",
            parent=self,
        )

    # UI.07: panel de consulta de rentas.
    def _crear_panel_rentas(self) -> None:
        """Construye el panel de administración de rentas."""
        panel = self._paneles["Rentas"]

        ttk.Label(
            panel,
            text="Administración de rentas",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=15)

        ttk.Button(
            panel,
            text="Actualizar rentas",
            command=self._actualizar_rentas,
        ).pack(pady=5)
        self._crear_formulario_renta(panel)
        self._crear_formulario_linea(panel)
        self._crear_formulario_estado(panel)

        contenedor = ttk.Frame(panel)
        contenedor.pack(
            fill="both", expand=True, padx=15, pady=15
        )

        columnas = (
            "clave",
            "productora",
            "fecha",
            "estado",
            "lineas",
            "total",
        )

        self._tabla_rentas = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            selectmode="browse",
        )

        encabezados = (
            ("clave", "Clave", 100),
            ("productora", "Productora", 220),
            ("fecha", "Fecha", 110),
            ("estado", "Estado", 120),
            ("lineas", "Líneas", 70),
            ("total", "Total (MXN)", 130),
        )

        for identificador, titulo, ancho in encabezados:
            self._tabla_rentas.heading(
                identificador, text=titulo
            )
            self._tabla_rentas.column(
                identificador,
                width=ancho,
                anchor="center",
            )

        barra = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self._tabla_rentas.yview,
        )

        self._tabla_rentas.configure(
            yscrollcommand=barra.set
        )

        barra.pack(side="right", fill="y")
        self._tabla_rentas.pack(
            side="left", fill="both", expand=True
        )

        self._actualizar_rentas()

    # UI.07: consulta mediante el controlador.
    def _actualizar_rentas(self) -> None:
        """Actualiza la tabla con las rentas registradas."""
        for elemento in self._tabla_rentas.get_children():
            self._tabla_rentas.delete(elemento)

        for renta in self._controlador.rentas():
            self._tabla_rentas.insert(
                "",
                "end",
                values=(
                    renta["clave"],
                    renta["productora"],
                    renta["fecha"],
                    renta["estado"],
                    renta["lineas"],
                    renta["total"],
                ),
            )

    # UI.07.4: formulario de apertura de rentas.
    def _crear_formulario_renta(
        self, panel: ttk.Frame
    ) -> None:
        """Construye el formulario de apertura de rentas.

        Args:
            panel: Contenedor gráfico del formulario.
        """
        formulario = ttk.LabelFrame(
            panel, text="Abrir nueva renta"
        )
        formulario.pack(fill="x", padx=15, pady=10)

        self._productora_renta = tk.StringVar()

        ttk.Label(
            formulario, text="Productora:"
        ).grid(row=0, column=0, padx=10, pady=10)

        self._selector_productora = ttk.Combobox(
            formulario,
            textvariable=self._productora_renta,
            state="readonly",
            width=40,
            postcommand=self._actualizar_selector_productoras,
        )
        self._selector_productora.grid(
            row=0, column=1, padx=10, pady=10
        )

        ttk.Button(
            formulario,
            text="Abrir renta",
            command=self._abrir_renta,
        ).grid(row=0, column=2, padx=10, pady=10)

        # EXT.04: botones de administración de rentas.
        ttk.Button(
            formulario,
            text="Modificar renta",
            command=self._modificar_renta,
        ).grid(row=0, column=3, padx=10, pady=10)

        ttk.Button(
            formulario,
            text="Eliminar renta",
            command=self._eliminar_renta,
        ).grid(row=0, column=4, padx=10, pady=10)

        self._actualizar_selector_productoras()

    # UI.07.4: consulta de productoras disponibles.
    def _actualizar_selector_productoras(self) -> None:
        """Actualiza las opciones de productoras registradas."""
        opciones = tuple(
            f"{fila['clave']} - {fila['nombre']}"
            for fila in self._controlador.productoras()
        )

        self._selector_productora.configure(values=opciones)

        if self._productora_renta.get() not in opciones:
            self._productora_renta.set("")

    # UI.07.4: apertura mediante el controlador.
    def _abrir_renta(self) -> None:
        """Solicita la apertura de una renta y actualiza la tabla."""
        seleccion = self._productora_renta.get()

        if not seleccion:
            messagebox.showerror(
                "Datos incompletos",
                "Selecciona una productora.",
                parent=self,
            )
            return

        clave_productora = seleccion.split(" - ", 1)[0]

        try:
            clave = self._controlador.abrir(clave_productora)
        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "Error al abrir renta",
                str(error),
                parent=self,
            )
            return

        self._productora_renta.set("")
        self._actualizar_rentas()

        messagebox.showinfo(
            "Registro exitoso",
            f"Renta abierta: {clave}",
            parent=self,
        )

    # EXT.04: recuperación de la renta seleccionada.
    def _clave_renta_seleccionada(self) -> str:
        """Recupera la clave de la renta seleccionada."""
        seleccion = self._tabla_rentas.selection()

        if not seleccion:
            raise ValueError("Selecciona una renta de la tabla")

        valores = self._tabla_rentas.item(
            seleccion[0], "values"
        )

        return str(valores[0])

    # EXT.04: modificación mediante el controlador.
    def _modificar_renta(self) -> None:
        """Modifica la productora de la renta seleccionada."""
        try:
            clave = self._clave_renta_seleccionada()
            seleccion = self._productora_renta.get()

            if not seleccion:
                raise ValueError(
                    "Selecciona la nueva productora"
                )

            clave_productora = seleccion.split(" - ", 1)[0]

            if not messagebox.askyesno(
                "Confirmar modificación",
                f"¿Deseas cambiar la productora de {clave}?",
                parent=self,
            ):
                return

            self._controlador.modificar_renta(
                clave,
                clave_productora,
            )

        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "No se pudo modificar",
                str(error),
                parent=self,
            )
            return

        self._productora_renta.set("")
        self._actualizar_rentas()
        self._actualizar_selector_rentas()

        messagebox.showinfo(
            "Modificación exitosa",
            f"Renta actualizada: {clave}",
            parent=self,
        )

    # EXT.04: eliminación mediante el controlador.
    def _eliminar_renta(self) -> None:
        """Solicita confirmación y elimina la renta seleccionada."""
        try:
            clave = self._clave_renta_seleccionada()

            if not messagebox.askyesno(
                "Confirmar eliminación",
                f"¿Deseas eliminar la renta {clave}?",
                parent=self,
            ):
                return

            self._controlador.eliminar_renta(clave)

        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "No se pudo eliminar",
                str(error),
                parent=self,
            )
            return

        self._actualizar_rentas()
        self._actualizar_selector_rentas()

        messagebox.showinfo(
            "Eliminación exitosa",
            f"Renta eliminada: {clave}",
            parent=self,
        )


    # UI.07.6: formulario para agregar equipos a una renta.
    def _crear_formulario_linea(self, panel: ttk.Frame) -> None:
        """Construye el formulario de incorporación de equipos.

        Args:
            panel: Contenedor gráfico del formulario.
        """
        formulario = ttk.LabelFrame(
            panel, text="Agregar equipo a una renta"
        )
        formulario.pack(fill="x", padx=15, pady=10)

        self._renta_linea = tk.StringVar()
        self._equipo_linea = tk.StringVar()
        self._dias_linea = tk.StringVar(value="1")

        ttk.Label(formulario, text="Renta:").grid(
            row=0, column=0, padx=10, pady=5
        )

        self._selector_renta_linea = ttk.Combobox(
            formulario,
            textvariable=self._renta_linea,
            state="readonly",
            width=25,
            postcommand=self._actualizar_selector_rentas,
        )
        self._selector_renta_linea.grid(
            row=0, column=1, padx=10, pady=5
        )

        ttk.Label(formulario, text="Equipo:").grid(
            row=0, column=2, padx=10, pady=5
        )

        self._selector_equipo_linea = ttk.Combobox(
            formulario,
            textvariable=self._equipo_linea,
            state="readonly",
            width=30,
            postcommand=self._actualizar_selector_equipos,
        )
        self._selector_equipo_linea.grid(
            row=0, column=3, padx=10, pady=5
        )

        ttk.Label(formulario, text="Dias:").grid(
            row=0, column=4, padx=10, pady=5
        )

        ttk.Entry(
            formulario,
            textvariable=self._dias_linea,
            width=6,
        ).grid(row=0, column=5, padx=10, pady=5)

        ttk.Button(
            formulario,
            text="Agregar equipo",
            command=self._agregar_linea,
        ).grid(row=0, column=6, padx=10, pady=5)

        # EXT.05: administración de líneas existentes.
        ttk.Button(
            formulario,
            text="Consultar y editar lineas",
            command=self._administrar_lineas,
        ).grid(
            row=1, column=0, columnspan=7, pady=5
        )

    # UI.07.6: consulta de rentas abiertas.
    def _actualizar_selector_rentas(self) -> None:
        """Actualiza las opciones de rentas abiertas."""
        opciones = tuple(
            fila["clave"]
            for fila in self._controlador.rentas()
            if str(fila["estado"]).lower() == "abierta"
        )

        self._selector_renta_linea.configure(values=opciones)

        if self._renta_linea.get() not in opciones:
            self._renta_linea.set("")

    # UI.07.6: consulta de equipos registrados.
    def _actualizar_selector_equipos(self) -> None:
        """Actualiza las opciones de equipos registrados."""
        opciones = tuple(
            f"{fila['clave']} - {fila['nombre']}"
            for fila in self._controlador.equipos()
        )

        self._selector_equipo_linea.configure(values=opciones)

        if self._equipo_linea.get() not in opciones:
            self._equipo_linea.set("")

    # UI.07.6: incorporación mediante el controlador.
    def _agregar_linea(self) -> None:
        """Agrega un equipo a la renta y actualiza la tabla."""
        clave_renta = self._renta_linea.get()
        seleccion = self._equipo_linea.get()

        if not clave_renta or not seleccion:
            messagebox.showerror(
                "Datos incompletos",
                "Selecciona una renta y un equipo.",
                parent=self,
            )
            return

        clave_equipo = seleccion.split(" - ", 1)[0]

        try:
            dias = int(self._dias_linea.get())

            self._controlador.agregar(
                clave_renta,
                clave_equipo,
                dias,
            )
        except (ValueError, KeyError, RuntimeError) as error:
            messagebox.showerror(
                "Error al agregar equipo",
                str(error),
                parent=self,
            )
            return

        self._equipo_linea.set("")
        self._dias_linea.set("1")
        self._actualizar_rentas()

        messagebox.showinfo(
            "Registro exitoso",
            "Equipo agregado a la renta.",
            parent=self,
        )

    # EXT.05: ventana de administración de líneas.
    def _administrar_lineas(self) -> None:
        """Abre el detalle y administración de líneas de una renta."""
        try:
            clave = self._clave_renta_seleccionada()
            filas = self._controlador.lineas(clave)

        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "No se pudieron consultar las lineas",
                str(error),
                parent=self,
            )
            return

        ventana = tk.Toplevel(self)
        ventana.title(f"Detalle de renta - {clave}")
        ventana.geometry("850x450")
        ventana.transient(self)

        columnas = (
            "indice", "equipo", "nombre", "dias", "importe"
        )

        tabla = ttk.Treeview(
            ventana,
            columns=columnas,
            show="headings",
            selectmode="browse",
            height=8,
        )

        encabezados = (
            ("indice", "No.", 50),
            ("equipo", "Clave equipo", 110),
            ("nombre", "Equipo", 240),
            ("dias", "Dias", 70),
            ("importe", "Importe (MXN)", 130),
        )

        for identificador, titulo, ancho in encabezados:
            tabla.heading(identificador, text=titulo)
            tabla.column(
                identificador,
                width=ancho,
                anchor="center",
            )

        tabla.pack(fill="both", expand=True, padx=15, pady=15)

        formulario = ttk.Frame(ventana)
        formulario.pack(fill="x", padx=15, pady=10)

        equipo_var = tk.StringVar()
        dias_var = tk.StringVar(value="1")

        opciones = tuple(
            f"{equipo['clave']} - {equipo['nombre']}"
            for equipo in self._controlador.equipos()
        )

        ttk.Label(formulario, text="Equipo:").grid(
            row=0, column=0, padx=5, pady=5
        )

        ttk.Combobox(
            formulario,
            textvariable=equipo_var,
            values=opciones,
            state="readonly",
            width=40,
        ).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(formulario, text="Dias:").grid(
            row=0, column=2, padx=5, pady=5
        )

        ttk.Entry(
            formulario,
            textvariable=dias_var,
            width=8,
        ).grid(row=0, column=3, padx=5, pady=5)

        def actualizar() -> None:
            """Recarga las líneas y limpia la selección."""
            nonlocal filas

            filas = self._controlador.lineas(clave)

            for elemento in tabla.get_children():
                tabla.delete(elemento)

            for fila in filas:
                tabla.insert(
                    "",
                    "end",
                    iid=fila["indice"],
                    values=(
                        int(fila["indice"]) + 1,
                        fila["equipo"],
                        fila["nombre"],
                        fila["dias"],
                        fila["importe"],
                    ),
                )

            equipo_var.set("")
            dias_var.set("1")
            self._actualizar_rentas()

        def indice_seleccionado() -> int:
            """Obtiene el índice interno de la línea seleccionada."""
            seleccion = tabla.selection()

            if not seleccion:
                raise ValueError(
                    "Selecciona una linea de la tabla"
                )

            return int(seleccion[0])

        def seleccionar(evento: tk.Event) -> None:
            """Carga el equipo y los días de la línea seleccionada."""
            if not tabla.selection():
                return

            indice = indice_seleccionado()
            fila = filas[indice]

            equipo_var.set(
                f"{fila['equipo']} - {fila['nombre']}"
            )
            dias_var.set(fila["dias"])

        def verificar_seleccion() -> None:
            """Comprueba que las líneas consultadas siguen vigentes."""
            if self._controlador.lineas(clave) != filas:
                actualizar()
                raise ValueError(
                    "Las lineas cambiaron. Selecciona nuevamente."
                )

        def modificar() -> None:
            """Modifica la línea seleccionada mediante el controlador."""
            try:
                indice = indice_seleccionado()
                seleccion = equipo_var.get()

                if not seleccion:
                    raise ValueError("Selecciona un equipo")

                clave_equipo = seleccion.split(" - ", 1)[0]
                dias = int(dias_var.get())

                if not messagebox.askyesno(
                    "Confirmar modificacion",
                    "Deseas modificar la linea seleccionada?",
                    parent=ventana,
                ):
                    return

                verificar_seleccion()

                self._controlador.modificar_linea(
                    clave, indice, clave_equipo, dias
                )

                actualizar()

            except (ValueError, KeyError, RuntimeError) as error:
                messagebox.showerror(
                    "No se pudo modificar",
                    str(error),
                    parent=ventana,
                )
                return

            messagebox.showinfo(
                "Modificacion exitosa",
                "Linea actualizada correctamente.",
                parent=ventana,
            )

        def eliminar() -> None:
            """Elimina la línea seleccionada mediante el controlador."""
            try:
                indice = indice_seleccionado()

                if not messagebox.askyesno(
                    "Confirmar eliminacion",
                    "Deseas eliminar la linea seleccionada?",
                    parent=ventana,
                ):
                    return

                verificar_seleccion()

                self._controlador.eliminar_linea(clave, indice)
                actualizar()

            except (ValueError, KeyError, RuntimeError) as error:
                messagebox.showerror(
                    "No se pudo eliminar",
                    str(error),
                    parent=ventana,
                )
                return

            messagebox.showinfo(
                "Eliminacion exitosa",
                "Linea eliminada correctamente.",
                parent=ventana,
            )

        tabla.bind("<<TreeviewSelect>>", seleccionar)

        botones = ttk.Frame(ventana)
        botones.pack(pady=10)

        ttk.Button(
            botones,
            text="Modificar linea",
            command=modificar,
        ).pack(side="left", padx=10)

        ttk.Button(
            botones,
            text="Eliminar linea",
            command=eliminar,
        ).pack(side="left", padx=10)

        ttk.Button(
            botones,
            text="Cerrar",
            command=ventana.destroy,
        ).pack(side="left", padx=10)

        actualizar()
        ventana.grab_set()

    # UI.08.2: formulario de cambio de estado.
    def _crear_formulario_estado(
        self, panel: ttk.Frame
    ) -> None:
        """Construye el formulario de cambio de estado.

        Args:
            panel: Contenedor gráfico del formulario.
        """
        formulario = ttk.LabelFrame(
            panel, text="Cambiar estado de renta"
        )
        formulario.pack(fill="x", padx=15, pady=10)

        self._renta_estado = tk.StringVar()
        self._nuevo_estado = tk.StringVar(value="EN_CURSO")

        ttk.Label(
            formulario, text="Renta:"
        ).grid(row=0, column=0, padx=10, pady=10)

        self._selector_renta_estado = ttk.Combobox(
            formulario,
            textvariable=self._renta_estado,
            state="readonly",
            width=25,
            postcommand=self._actualizar_selector_estados,
        )
        self._selector_renta_estado.grid(
            row=0, column=1, padx=10, pady=10
        )

        ttk.Label(
            formulario, text="Nuevo estado:"
        ).grid(row=0, column=2, padx=10, pady=10)

        ttk.Combobox(
            formulario,
            textvariable=self._nuevo_estado,
            values=(
                "ABIERTA",
                "EN_CURSO",
                "CERRADA",
                "CANCELADA",
            ),
            state="readonly",
            width=18,
        ).grid(row=0, column=3, padx=10, pady=10)

        ttk.Button(
            formulario,
            text="Cambiar estado",
            command=self._cambiar_estado,
        ).grid(row=0, column=4, padx=10, pady=10)

    # UI.08.3: consulta de rentas para cambiar estado.
    def _actualizar_selector_estados(self) -> None:
        """Actualiza las rentas disponibles en el selector."""
        opciones = tuple(
            str(fila["clave"])
            for fila in self._controlador.rentas()
        )

        self._selector_renta_estado.configure(
            values=opciones
        )

        if self._renta_estado.get() not in opciones:
            self._renta_estado.set("")

    # UI.08.4: delegación del cambio de estado.
    def _cambiar_estado(self) -> None:
        """Solicita el cambio de estado y actualiza la tabla."""
        clave = self._renta_estado.get()
        estado = self._nuevo_estado.get()

        if not clave:
            messagebox.showerror(
                "Datos incompletos",
                "Selecciona una renta.",
                parent=self,
            )
            return

        try:
            self._controlador.cambiar(clave, estado)
        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "Error al cambiar estado",
                str(error),
                parent=self,
            )
            return

        self._actualizar_rentas()

        messagebox.showinfo(
            "Cambio exitoso",
            f"Renta {clave}: {estado}",
            parent=self,
        )

    # UI.09.1: construcción del panel de reportes.
    # EXT.07.03 - Panel visual de reportes
    def _crear_panel_reportes(self) -> None:
        """Construye el panel de reportes mediante secciones."""
        panel = self._paneles["Reportes"]

        ttk.Label(
            panel,
            text="Reportes del sistema",
            font=("Segoe UI", 16, "bold"),
        ).pack(pady=15)

        ttk.Button(
            panel,
            text="Actualizar reportes",
            command=self._actualizar_reportes,
        ).pack(pady=5)

        self._contenedor_reportes = ttk.Frame(panel)
        self._contenedor_reportes.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15,
        )

        for columna in range(2):
            self._contenedor_reportes.columnconfigure(
                columna, weight=1
            )

        for fila in range(2):
            self._contenedor_reportes.rowconfigure(
                fila, weight=1
            )

        self._actualizar_reportes()

    # UI.09.2: consulta de reportes mediante el controlador.
    # EXT.07.03 - Actualización visual de reportes
    def _actualizar_reportes(self) -> None:
        """Actualiza las secciones con los reportes del sistema."""
        reportes = self._controlador.reportes()

        for elemento in self._contenedor_reportes.winfo_children():
            elemento.destroy()

        for indice, (nombre, resultado) in enumerate(
                reportes.items()
        ):
            seccion = ttk.LabelFrame(
                self._contenedor_reportes,
                text=nombre,
                padding=20,
            )

            seccion.grid(
                row=indice // 2,
                column=indice % 2,
                sticky="nsew",
                padx=10,
                pady=10,
            )

            ttk.Label(
                seccion,
                text=resultado,
                font=("Segoe UI", 13),
                justify="left",
                anchor="w",
                wraplength=420,
            ).pack(
                fill="both",
                expand=True,
                padx=10,
                pady=10,
            )

    # UI.09.1: panel de consulta de eventos del sistema.
    # EXT.01.5: presentación del historial persistente.
    def _crear_panel_eventos(self) -> None:
        """Construye el panel de historial de eventos del sistema."""
        panel = self._paneles["Eventos"]

        ttk.Label(
            panel,
            text="Eventos y monitor del sistema",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=15)

        ttk.Label(
            panel,
            text=(
                "Historial persistente | "
                "Actualización automática cada 500 ms"
            ),
        ).pack(pady=5)

        ttk.Button(
            panel,
            text="Actualizar historial",
            command=self._actualizar_eventos,
        ).pack(pady=5)

        contenedor = ttk.Frame(panel)
        contenedor.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10,
        )

        columnas = ("fecha_hora", "evento", "detalle")

        self._tabla_eventos = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            selectmode="browse",
        )

        encabezados = (
            ("fecha_hora", "Fecha y hora", 260),
            ("evento", "Tipo de evento", 160),
            ("detalle", "Detalle", 450),
        )

        for columna, titulo, ancho in encabezados:
            self._tabla_eventos.heading(
                columna, text=titulo
            )
            self._tabla_eventos.column(
                columna,
                width=ancho,
                anchor="center",
            )

        desplazamiento = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self._tabla_eventos.yview,
        )

        self._tabla_eventos.configure(
            yscrollcommand=desplazamiento.set
        )

        desplazamiento.pack(side="right", fill="y")

        self._tabla_eventos.pack(
            side="left",
            fill="both",
            expand=True,
        )

        self._actualizar_eventos()

    # EXT.01.5: recuperación del historial mediante el controlador.
    def _actualizar_eventos(self) -> None:
        """Actualiza la tabla con el historial persistente.

        Recupera los eventos mediante el controlador y
        reemplaza las filas anteriores para evitar duplicados.
        """
        historial = self._controlador.historial_eventos()

        for elemento in self._tabla_eventos.get_children():
            self._tabla_eventos.delete(elemento)

        for evento in historial:
            self._tabla_eventos.insert(
                "",
                "end",
                values=(
                    evento["fecha_hora"],
                    evento["evento"],
                    evento["detalle"],
                ),
            )

        elementos = self._tabla_eventos.get_children()

        if elementos:
            self._tabla_eventos.see(elementos[-1])

    # UI.09.1: consumo de eventos desde el hilo gráfico.
    # EXT.01.5: sincronización con el historial persistente.
    def _sondear_eventos(self) -> None:
        """Detecta eventos pendientes y actualiza el historial.

        Consume las notificaciones de la cola y consulta
        el historial persistente mediante el controlador.

        Programa un nuevo sondeo después de 500 milisegundos
        desde el hilo principal de Tkinter.
        """
        eventos = self._controlador.pendientes()

        if eventos:
            self._actualizar_eventos()
            self._actualizar_rentas()

        self._id_sondeo = self.after(
            500,
            self._sondear_eventos,
        )

    # UI.09.1: cancelación del sondeo al cerrar la ventana.
    def destroy(self) -> None:
        """Cancela el sondeo periódico y destruye la ventana."""
        if self._id_sondeo is not None:
            self.after_cancel(self._id_sondeo)
            self._id_sondeo = None

        super().destroy()

# UI.03: ciclo de vida del servicio durante la ejecución gráfica.
def main() -> None:
    """Ejecuta la interfaz con el controlador activo.

    Mantiene disponibles los recursos del servicio mientras
    la ventana permanece abierta y los libera al finalizar.
    """
    with abrir_controlador() as controlador:
        ventana = VentanaPrincipal(controlador)
        ventana.mainloop()


if __name__ == "__main__":
    main()
