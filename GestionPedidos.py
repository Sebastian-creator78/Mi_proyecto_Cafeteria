import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import customtkinter as ctk

# Intentar importar tkcalendar de forma segura
try:
    from tkcalendar import DateEntry

    CALENDAR_AVAILABLE = True
except ImportError:
    CALENDAR_AVAILABLE = False

# Intentar importar pandas y openpyxl para exportación a Excel
try:
    import pandas as pd

    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

# Configuración inicial de CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")


class SelectorProductosModal(ctk.CTkToplevel):
    """Ventana flotante para seleccionar múltiples productos y sus cantidades."""

    def __init__(self, parent, productos_catalogo, callback_guardar):
        super().__init__(parent)
        self.title("Selección Múltiple de Productos")
        self.geometry("480x520")
        self.transient(parent)
        self.grab_set()

        self.callback_guardar = callback_guardar
        self.vars_productos = {}

        ctk.CTkLabel(
            self,
            text="Seleccione los productos y cantidades:",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=(15, 10))

        # Contenedor scrollable para los productos
        self.scroll_frame = ctk.CTkScrollableFrame(
            self, fg_color="transparent", width=440, height=360
        )
        self.scroll_frame.pack(padx=15, pady=5, fill="both", expand=True)

        for prod in productos_catalogo:
            row_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=4)

            var_check = ctk.BooleanVar(value=False)
            chk = ctk.CTkCheckBox(
                row_frame, text=prod, variable=var_check, font=("Segoe UI", 11)
            )
            chk.pack(side="left", padx=5)

            entry_cant = ctk.CTkEntry(
                row_frame, width=60, height=28, placeholder_text="Cant"
            )
            entry_cant.insert(0, "1")
            entry_cant.pack(side="right", padx=5)

            self.vars_productos[prod] = (var_check, entry_cant)

        # Botón aceptar
        self.btn_aceptar = ctk.CTkButton(
            self,
            text="✅ Confirmar Selección",
            command=self.confirmar,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            height=38,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_aceptar.pack(pady=15)

    def confirmar(self):
        seleccionados = []
        for prod, (var, entry) in self.vars_productos.items():
            if var.get():
                cant = entry.get().strip() or "1"
                seleccionados.append({"producto": prod, "cantidad": cant})

        if not seleccionados:
            messagebox.showwarning(
                "Aviso", "Debes seleccionar al menos un producto.", parent=self
            )
            return

        self.callback_guardar(seleccionados)
        self.destroy()


class FichaClienteModal(ctk.CTkToplevel):
    """Ventana emergente para cargar los datos de la ficha de cliente."""

    def __init__(self, parent, callback_agregar, numeros_libres=None):
        super().__init__(parent)
        self.title("Ficha de Cliente")
        self.geometry("460x740")
        self.minsize(420, 680)
        self.transient(parent)
        self.grab_set()

        self.callback_agregar = callback_agregar
        self.numeros_libres = list(numeros_libres or [])

        ctk.CTkLabel(
            self,
            text="📋 Ficha de Cliente",
            font=("Segoe UI", 18, "bold"),
            text_color="#FF9800",
        ).pack(side="top", pady=(14, 8))

        self.btn_agregar_cliente = ctk.CTkButton(
            self,
            text="Agregar Nuevo Cliente",
            command=self.guardar_ficha,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            height=40,
            font=("Segoe UI", 13, "bold"),
        )
        self.btn_agregar_cliente.pack(side="bottom", padx=20, pady=(8, 16), fill="x")

        form_modal = ctk.CTkFrame(
            self, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10
        )
        form_modal.pack(side="top", padx=20, pady=(0, 6), fill="both", expand=True)
        form_modal.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(form_modal, text="Nombre:", font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, padx=15, pady=(8, 1), sticky="w"
        )
        self.entry_nombre = ctk.CTkEntry(
            form_modal, placeholder_text="Nombre completo o razón social", height=30
        )
        self.entry_nombre.grid(row=1, column=0, padx=15, pady=(0, 4), sticky="ew")

        ctk.CTkLabel(form_modal, text="Dirección:", font=("Segoe UI", 11, "bold")).grid(
            row=2, column=0, padx=15, pady=(2, 1), sticky="w"
        )
        self.entry_direccion = ctk.CTkEntry(
            form_modal, placeholder_text="Calle, número, piso...", height=30
        )
        self.entry_direccion.grid(row=3, column=0, padx=15, pady=(0, 4), sticky="ew")

        ctk.CTkLabel(form_modal, text="Localidad:", font=("Segoe UI", 11, "bold")).grid(
            row=4, column=0, padx=15, pady=(2, 1), sticky="w"
        )
        self.entry_localidad = ctk.CTkEntry(
            form_modal, placeholder_text="Ciudad / Localidad", height=30
        )
        self.entry_localidad.grid(row=5, column=0, padx=15, pady=(0, 4), sticky="ew")

        ctk.CTkLabel(form_modal, text="DNI / NIE:", font=("Segoe UI", 11, "bold")).grid(
            row=6, column=0, padx=15, pady=(2, 1), sticky="w"
        )
        self.entry_dni = ctk.CTkEntry(
            form_modal, placeholder_text="Documento de identidad", height=30
        )
        self.entry_dni.grid(row=7, column=0, padx=15, pady=(0, 4), sticky="ew")

        ctk.CTkLabel(
            form_modal, text="Número Cliente:", font=("Segoe UI", 11, "bold")
        ).grid(row=8, column=0, padx=15, pady=(2, 1), sticky="w")
        self.entry_num_cliente = ctk.CTkEntry(
            form_modal, placeholder_text="Ej. CLI-001", height=30
        )
        self.entry_num_cliente.grid(row=9, column=0, padx=15, pady=(0, 4), sticky="ew")
        if self.numeros_libres:
            self.entry_num_cliente.insert(0, self.numeros_libres[0])

        ctk.CTkLabel(
            form_modal, text="Ordenar por:", font=("Segoe UI", 11, "bold")
        ).grid(row=10, column=0, padx=15, pady=(2, 1), sticky="w")
        self.combo_orden = ctk.CTkComboBox(
            form_modal, values=["Cliente Nuevo", "Medio", "Vitalicio"], height=30
        )
        self.combo_orden.set("Cliente Nuevo")
        self.combo_orden.grid(row=11, column=0, padx=15, pady=(0, 4), sticky="ew")

        ctk.CTkLabel(
            form_modal, text="Correo Electrónico:", font=("Segoe UI", 11, "bold")
        ).grid(row=12, column=0, padx=15, pady=(2, 1), sticky="w")
        self.entry_email = ctk.CTkEntry(
            form_modal, placeholder_text="correo@ejemplo.com", height=30
        )
        self.entry_email.grid(row=13, column=0, padx=15, pady=(0, 4), sticky="ew")

        ctk.CTkLabel(form_modal, text="Teléfono:", font=("Segoe UI", 11, "bold")).grid(
            row=14, column=0, padx=15, pady=(2, 1), sticky="w"
        )
        self.entry_telefono = ctk.CTkEntry(
            form_modal, placeholder_text="Número de teléfono", height=30
        )
        self.entry_telefono.grid(row=15, column=0, padx=15, pady=(0, 8), sticky="ew")

        if self.numeros_libres:
            libres_txt = ", ".join(self.numeros_libres)
            self.after(
                120,
                lambda: messagebox.showinfo(
                    "Número de Cliente Libre",
                    f"Al borrar un cliente anterior, quedó disponible el número de cliente: {libres_txt}",
                    parent=self,
                ),
            )

    def guardar_ficha(self):
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            messagebox.showwarning(
                "Campo Obligatorio",
                "Debes ingresar el nombre del cliente.",
                parent=self,
            )
            return

        ficha = {
            "nombre": nombre,
            "direccion": self.entry_direccion.get().strip(),
            "localidad": self.entry_localidad.get().strip(),
            "dni_nie": self.entry_dni.get().strip(),
            "numero_cliente": self.entry_num_cliente.get().strip(),
            "ordenar_por": self.combo_orden.get().strip(),
            "correo_electronico": self.entry_email.get().strip(),
            "telefono": self.entry_telefono.get().strip(),
        }

        self.callback_agregar(ficha)
        self.destroy()


class VerClientesModal(ctk.CTkToplevel):
    """Ventana emergente para ver clientes y sus estadísticas de compra (fidelizados y no fidelizados)."""

    def __init__(self, parent, datos_clientes):
        super().__init__(parent)
        self.title("Clientes y Estadísticas de Compra")
        self.geometry("620x620")
        self.minsize(520, 520)
        self.transient(parent)
        self.grab_set()

        self.datos_clientes = datos_clientes

        ctk.CTkLabel(
            self,
            text="👥 Clientes Cargados",
            font=("Segoe UI", 18, "bold"),
            text_color="#FF9800",
        ).pack(pady=(14, 8))

        self.btn_estadisticas = ctk.CTkButton(
            self,
            text="📈 Ver Estadísticas de Compra",
            command=self.mostrar_estadisticas,
            fg_color="#0288D1",
            hover_color="#01579B",
            height=36,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_estadisticas.pack(pady=(0, 10))

        self.scroll_clientes = ctk.CTkScrollableFrame(
            self, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10, height=220
        )
        self.scroll_clientes.pack(padx=20, pady=(0, 10), fill="both", expand=True)

        if not self.datos_clientes:
            ctk.CTkLabel(
                self.scroll_clientes,
                text="No hay clientes registrados todavía.",
                font=("Segoe UI", 12),
            ).pack(pady=20)
        else:
            for cliente, info in self.datos_clientes.items():
                ficha = info.get("ficha", {})
                num_cli = ficha.get("numero_cliente", "-") or "-"
                cant_pedidos = len(info.get("historial", []))
                total_eur = sum(p.get("total", 0.0) for p in info.get("historial", []))
                fila = ctk.CTkFrame(
                    self.scroll_clientes,
                    fg_color=("#f4f6f8", "#252525"),
                    corner_radius=8,
                )
                fila.pack(fill="x", padx=8, pady=4)
                ctk.CTkLabel(
                    fila,
                    text=f"• {cliente}  |  Nº Cliente: {num_cli}  |  Pedidos: {cant_pedidos}  |  Total: {total_eur:.2f} €",
                    font=("Segoe UI", 11),
                    anchor="w",
                ).pack(fill="x", padx=12, pady=8)

        self.panel_estadisticas = ctk.CTkFrame(
            self, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10
        )
        self.panel_estadisticas.pack(padx=20, pady=(0, 16), fill="both", expand=True)
        self.panel_estadisticas.grid_rowconfigure(0, weight=1)
        self.panel_estadisticas.grid_columnconfigure((0, 1), weight=1)

        self.txt_fidelizados = ctk.CTkTextbox(
            self.panel_estadisticas, height=180, font=("Segoe UI", 11)
        )
        self.txt_fidelizados.grid(row=0, column=0, padx=(10, 5), pady=10, sticky="nsew")
        self.txt_fidelizados.insert(
            "1.0",
            "Fidelizados:\nPulsa 'Ver Estadísticas de Compra' para cargar la lista.",
        )
        self.txt_fidelizados.configure(state="disabled")

        self.txt_no_fidelizados = ctk.CTkTextbox(
            self.panel_estadisticas, height=180, font=("Segoe UI", 11)
        )
        self.txt_no_fidelizados.grid(
            row=0, column=1, padx=(5, 10), pady=10, sticky="nsew"
        )
        self.txt_no_fidelizados.insert(
            "1.0",
            "No Fidelizados:\nPulsa 'Ver Estadísticas de Compra' para cargar la lista.",
        )
        self.txt_no_fidelizados.configure(state="disabled")

    def mostrar_estadisticas(self):
        fidelizados = []
        no_fidelizados = []

        for cliente, info in self.datos_clientes.items():
            historial = info.get("historial", [])
            num_pedidos = len(historial)
            total_eur = sum(p.get("total", 0.0) for p in historial)
            detalle = f"• {cliente} ({num_pedidos} pedidos - {total_eur:.2f} €)"
            if num_pedidos >= 2:
                fidelizados.append(detalle)
            else:
                no_fidelizados.append(detalle)

        texto_fid = "✅ CLIENTES FIDELIZADOS\n" + ("─" * 28) + "\n"
        texto_fid += (
            "\n".join(fidelizados) if fidelizados else "(Ningún cliente fidelizado aún)"
        )

        texto_nofid = "⏳ NO FIDELIZADOS\n" + ("─" * 28) + "\n"
        texto_nofid += (
            "\n".join(no_fidelizados)
            if no_fidelizados
            else "(Todos los clientes están fidelizados)"
        )

        self.txt_fidelizados.configure(state="normal")
        self.txt_fidelizados.delete("1.0", "end")
        self.txt_fidelizados.insert("1.0", texto_fid)
        self.txt_fidelizados.configure(state="disabled")

        self.txt_no_fidelizados.configure(state="normal")
        self.txt_no_fidelizados.delete("1.0", "end")
        self.txt_no_fidelizados.insert("1.0", texto_nofid)
        self.txt_no_fidelizados.configure(state="disabled")


class GestionPreciosModal(ctk.CTkToplevel):
    """Ventana emergente para ver la mercadería existente, añadir, actualizar en euros y eliminar."""

    def __init__(self, parent, catalogo_lista, precios_dict, callback_guardar):
        super().__init__(parent)
        self.title("Actualizar Precios y Mercadería")
        self.geometry("660x560")
        self.minsize(560, 500)
        self.transient(parent)
        self.grab_set()

        self.catalogo = list(catalogo_lista)
        self.precios = dict(precios_dict)
        self.callback_guardar = callback_guardar

        ctk.CTkLabel(
            self,
            text="💲 Mercadería y Precios (€)",
            font=("Segoe UI", 18, "bold"),
            text_color="#FF9800",
        ).pack(pady=(14, 8))

        # Lista de mercadería existente
        tabla_box = ctk.CTkFrame(
            self, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10
        )
        tabla_box.pack(padx=20, pady=(0, 12), fill="both", expand=True)
        tabla_box.grid_rowconfigure(0, weight=1)
        tabla_box.grid_columnconfigure(0, weight=1)

        self.tree_mercaderia = ttk.Treeview(
            tabla_box,
            columns=("Producto", "Precio (€)"),
            show="headings",
            selectmode="browse",
            height=9,
        )
        self.tree_mercaderia.heading(
            "Producto", text="Mercadería Existente", anchor="w"
        )
        self.tree_mercaderia.heading("Precio (€)", text="Precio (€)", anchor="center")
        self.tree_mercaderia.column("Producto", width=400, anchor="w", stretch=True)
        self.tree_mercaderia.column(
            "Precio (€)", width=140, anchor="center", stretch=False
        )

        scroll_m = ttk.Scrollbar(
            tabla_box, orient="vertical", command=self.tree_mercaderia.yview
        )
        self.tree_mercaderia.configure(yscrollcommand=scroll_m.set)
        self.tree_mercaderia.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=10)
        scroll_m.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=10)
        self.tree_mercaderia.bind("<<TreeviewSelect>>", self.cargar_seleccion_en_campos)

        # Panel de edición y acciones
        acciones_box = ctk.CTkFrame(
            self, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10
        )
        acciones_box.pack(padx=20, pady=(0, 16), fill="x")
        acciones_box.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            acciones_box, text="Nombre de Mercadería:", font=("Segoe UI", 11, "bold")
        ).grid(row=0, column=0, padx=12, pady=(10, 2), sticky="w")
        ctk.CTkLabel(
            acciones_box, text="Precio en Euros (€):", font=("Segoe UI", 11, "bold")
        ).grid(row=0, column=1, padx=12, pady=(10, 2), sticky="w")

        self.entry_nombre_prod = ctk.CTkEntry(
            acciones_box, placeholder_text="Ej. Café Colombia - 1 Kg", height=34
        )
        self.entry_nombre_prod.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="ew")

        self.entry_precio_eur = ctk.CTkEntry(
            acciones_box, placeholder_text="Ej. 18.50", height=34
        )
        self.entry_precio_eur.grid(row=1, column=1, padx=12, pady=(0, 12), sticky="ew")

        btns_row = ctk.CTkFrame(acciones_box, fg_color="transparent")
        btns_row.grid(row=2, column=0, columnspan=2, padx=12, pady=(0, 14), sticky="ew")
        btns_row.grid_columnconfigure((0, 1, 2), weight=1)

        self.btn_anadir = ctk.CTkButton(
            btns_row,
            text="➕ Añadir Mercadería",
            command=self.anadir_mercaderia,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            height=36,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_anadir.grid(row=0, column=0, padx=4, sticky="ew")

        self.btn_actualizar_eur = ctk.CTkButton(
            btns_row,
            text="💶 Actualizar en Euros",
            command=self.actualizar_en_euros,
            fg_color="#0288D1",
            hover_color="#01579B",
            height=36,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_actualizar_eur.grid(row=0, column=1, padx=4, sticky="ew")

        self.btn_eliminar = ctk.CTkButton(
            btns_row,
            text="🗑️ Eliminar Mercadería",
            command=self.eliminar_mercaderia,
            fg_color="#C62828",
            hover_color="#8E0000",
            height=36,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_eliminar.grid(row=0, column=2, padx=4, sticky="ew")

        self.refrescar_lista()

    def _parsear_precio(self, texto):
        limpio = texto.replace("€", "").replace(",", ".").strip()
        valor = float(limpio)
        if valor < 0:
            raise ValueError("Precio negativo")
        return round(valor, 2)

    def refrescar_lista(self, seleccionar_nombre=None):
        for item in self.tree_mercaderia.get_children():
            self.tree_mercaderia.delete(item)

        fila_a_seleccionar = None
        for prod in self.catalogo:
            precio_val = self.precios.get(prod, 0.0)
            iid = self.tree_mercaderia.insert(
                "", "end", values=(prod, f"{precio_val:.2f} €")
            )
            if seleccionar_nombre and prod == seleccionar_nombre:
                fila_a_seleccionar = iid

        if fila_a_seleccionar:
            self.tree_mercaderia.selection_set(fila_a_seleccionar)
            self.tree_mercaderia.focus(fila_a_seleccionar)

    def cargar_seleccion_en_campos(self, event=None):
        sel = self.tree_mercaderia.selection()
        if not sel:
            return
        valores = self.tree_mercaderia.item(sel[0], "values")
        if not valores:
            return
        nombre_prod, precio_txt = valores[0], valores[1]
        self.entry_nombre_prod.delete(0, "end")
        self.entry_nombre_prod.insert(0, nombre_prod)
        self.entry_precio_eur.delete(0, "end")
        self.entry_precio_eur.insert(0, precio_txt.replace("€", "").strip())

    def anadir_mercaderia(self):
        nombre = self.entry_nombre_prod.get().strip()
        precio_str = self.entry_precio_eur.get().strip()

        if not nombre or not precio_str:
            messagebox.showwarning(
                "Campos Incompletos",
                "Ingresa el nombre de la mercadería y su precio en euros.",
                parent=self,
            )
            return

        if nombre in self.catalogo:
            messagebox.showwarning(
                "Ya Existe",
                f"'{nombre}' ya está en la mercadería. Usa 'Actualizar en Euros'.",
                parent=self,
            )
            return

        try:
            precio_num = self._parsear_precio(precio_str)
        except ValueError:
            messagebox.showerror(
                "Precio Inválido",
                "Ingresa un importe válido en euros (ej. 18.50).",
                parent=self,
            )
            return

        self.catalogo.append(nombre)
        self.precios[nombre] = precio_num
        self.callback_guardar(self.catalogo, self.precios)
        self.refrescar_lista(seleccionar_nombre=nombre)
        messagebox.showinfo(
            "Mercadería Añadida",
            f"Se añadió '{nombre}' con precio {precio_num:.2f} €.",
            parent=self,
        )

    def actualizar_en_euros(self):
        sel = self.tree_mercaderia.selection()
        nombre_objetivo = self.entry_nombre_prod.get().strip()
        if sel and not nombre_objetivo:
            nombre_objetivo = self.tree_mercaderia.item(sel[0], "values")[0]

        if not nombre_objetivo or nombre_objetivo not in self.precios:
            messagebox.showwarning(
                "Selecciona Mercadería",
                "Selecciona un producto de la lista para actualizar su precio en euros.",
                parent=self,
            )
            return

        try:
            nuevo_precio = self._parsear_precio(self.entry_precio_eur.get())
        except ValueError:
            messagebox.showerror(
                "Precio Inválido",
                "Ingresa un precio válido en euros (ej. 19.00).",
                parent=self,
            )
            return

        self.precios[nombre_objetivo] = nuevo_precio
        self.callback_guardar(self.catalogo, self.precios)
        self.refrescar_lista(seleccionar_nombre=nombre_objetivo)
        messagebox.showinfo(
            "Precio Actualizado",
            f"Nuevo precio de '{nombre_objetivo}': {nuevo_precio:.2f} €.",
            parent=self,
        )

    def eliminar_mercaderia(self):
        sel = self.tree_mercaderia.selection()
        nombre_objetivo = ""
        if sel:
            nombre_objetivo = self.tree_mercaderia.item(sel[0], "values")[0]
        else:
            nombre_objetivo = self.entry_nombre_prod.get().strip()

        if not nombre_objetivo or nombre_objetivo not in self.catalogo:
            messagebox.showwarning(
                "Sin Selección",
                "Selecciona la mercadería que deseas eliminar.",
                parent=self,
            )
            return

        if len(self.catalogo) <= 1:
            messagebox.showwarning(
                "Aviso",
                "Debe quedar al menos un producto en la mercadería.",
                parent=self,
            )
            return

        confirmar = messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Deseas eliminar '{nombre_objetivo}' de la mercadería?",
            parent=self,
        )
        if not confirmar:
            return

        self.catalogo.remove(nombre_objetivo)
        self.precios.pop(nombre_objetivo, None)
        self.entry_nombre_prod.delete(0, "end")
        self.entry_precio_eur.delete(0, "end")
        self.callback_guardar(self.catalogo, self.precios)
        self.refrescar_lista()
        messagebox.showinfo(
            "Eliminado",
            f"Se eliminó '{nombre_objetivo}' de la mercadería.",
            parent=self,
        )


class AgendaDiaModal(ctk.CTkToplevel):
    """Ventana tipo agenda para consultar los pedidos programados o entregados en una fecha."""

    def __init__(self, parent, datos_clientes, fecha_inicial, fn_demora):
        super().__init__(parent)
        self.title("Agenda de Pedidos del Día")
        self.geometry("860x540")
        self.minsize(720, 440)
        self.transient(parent)
        self.grab_set()

        self.datos_clientes = datos_clientes
        self.fn_demora = fn_demora

        top_bar = ctk.CTkFrame(self, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10)
        top_bar.pack(padx=20, pady=(16, 10), fill="x")

        ctk.CTkLabel(
            top_bar,
            text="📅 Agenda del Día",
            font=("Segoe UI", 18, "bold"),
            text_color="#FF9800",
        ).pack(side="left", padx=15, pady=12)

        ctk.CTkLabel(
            top_bar, text="Fecha (DD/MM/YYYY):", font=("Segoe UI", 12, "bold")
        ).pack(side="left", padx=(10, 6))

        if CALENDAR_AVAILABLE:
            self.fecha_widget = DateEntry(
                top_bar,
                width=13,
                background="darkgreen",
                foreground="white",
                borderwidth=2,
                date_pattern="dd/mm/yyyy",
            )
            try:
                dt_init = datetime.strptime(fecha_inicial.strip(), "%d/%m/%Y")
                self.fecha_widget.set_date(dt_init)
            except Exception:
                pass
            self.fecha_widget.pack(side="left", padx=4)
            self.fecha_widget.bind(
                "<<DateEntrySelected>>", lambda e: self.cargar_agenda()
            )
        else:
            self.fecha_widget = ctk.CTkEntry(top_bar, width=130, height=32)
            self.fecha_widget.insert(
                0, fecha_inicial or datetime.now().strftime("%d/%m/%Y")
            )
            self.fecha_widget.pack(side="left", padx=4)

        ctk.CTkButton(
            top_bar,
            text="🔍 Ver Día",
            command=self.cargar_agenda,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            height=32,
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left", padx=8)

        self.lbl_resumen_dia = ctk.CTkLabel(
            top_bar,
            text="0 pedidos",
            font=("Segoe UI", 12, "bold"),
            text_color="#4CAF50",
        )
        self.lbl_resumen_dia.pack(side="right", padx=15)

        tabla_box = ctk.CTkFrame(
            self, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10
        )
        tabla_box.pack(padx=20, pady=(0, 18), fill="both", expand=True)
        tabla_box.grid_rowconfigure(0, weight=1)
        tabla_box.grid_columnconfigure(0, weight=1)

        cols = (
            "Tipo",
            "Cliente",
            "Nº Cliente",
            "Productos / Detalle",
            "Demora",
            "Total (€)",
        )
        self.tree_agenda = ttk.Treeview(
            tabla_box, columns=cols, show="headings", selectmode="browse"
        )
        anchos = {
            "Tipo": 105,
            "Cliente": 150,
            "Nº Cliente": 90,
            "Productos / Detalle": 280,
            "Demora": 90,
            "Total (€)": 95,
        }
        for c in cols:
            self.tree_agenda.heading(c, text=c, anchor="center")
            self.tree_agenda.column(
                c,
                width=anchos.get(c, 110),
                anchor="center",
                stretch=(c == "Productos / Detalle"),
            )

        scroll_a = ttk.Scrollbar(
            tabla_box, orient="vertical", command=self.tree_agenda.yview
        )
        self.tree_agenda.configure(yscrollcommand=scroll_a.set)
        self.tree_agenda.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=10)
        scroll_a.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=10)

        self.cargar_agenda()

    def _obtener_fecha(self):
        get_date_fn = getattr(self.fecha_widget, "get_date", None)
        if callable(get_date_fn):
            try:
                fecha_dt = get_date_fn()
                strftime_fn = getattr(fecha_dt, "strftime", None)
                if callable(strftime_fn):
                    return str(strftime_fn("%d/%m/%Y"))
            except Exception:
                pass
        return str(self.fecha_widget.get()).strip()
    
    def cargar_agenda(self):
        fecha_obj = self._obtener_fecha()
        for row in self.tree_agenda.get_children():
            self.tree_agenda.delete(row)

        coincidencias = 0
        suma_dia = 0.0

        for cliente, info in self.datos_clientes.items():
            num_cli = info.get("ficha", {}).get("numero_cliente", "").strip() or "-"
            for ped in info.get("historial", []):
                f_p = ped.get("fecha_pedido", "").strip()
                f_e = ped.get("fecha_entrega", "").strip()
                es_entrega = f_e == fecha_obj
                es_pedido = f_p == fecha_obj
                if not (es_entrega or es_pedido):
                    continue

                if es_entrega and es_pedido:
                    tipo_txt = "Pedido y Entrega"
                elif es_entrega:
                    tipo_txt = "Entrega"
                else:
                    tipo_txt = "Pedido"

                prods = ped.get("productos", [])
                if prods:
                    det_prod = ", ".join(
                        [
                            f"{p.get('cantidad', '1')}x {p.get('producto', '')}"
                            for p in prods
                        ]
                    )
                else:
                    det_prod = ped.get("producto", "Café")

                demora_txt = self.fn_demora(f_p, f_e)
                total_val = float(ped.get("total", 0.0))
                suma_dia += total_val
                coincidencias += 1

                self.tree_agenda.insert(
                    "",
                    "end",
                    values=(
                        tipo_txt,
                        cliente,
                        num_cli,
                        det_prod,
                        demora_txt,
                        f"{total_val:.2f} €",
                    ),
                )

        self.lbl_resumen_dia.configure(
            text=f"{fecha_obj}  |  {coincidencias} pedido{'s' if coincidencias != 1 else ''}  |  Total: {suma_dia:.2f} €"
        )


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Cafetería Express ☕ - Gestión Avanzada de Pedidos")
        self.geometry("1150x780")
        self.minsize(1000, 720)

        self.productos_catalogo = [
            "Café Arábica - 1 Kg",
            "Café Arábica - 1/2 Kg",
            "Café Robusta - 1 Kg",
            "Café Robusta - 1/2 Kg",
            "Café Libérica - 1 Kg",
            "Café Libérica - 1/2 Kg",
            "Café Excelsa - 1 Kg",
            "Café Excelsa - 1/2 Kg",
            "Sobres Azúcar Blanco (Paquete)",
            "Sobres Azúcar Moreno (Paquete)",
            "Removedores (x25 unidades)",
        ]

        # Precios unitarios de referencia (€) para suma automática del pedido
        self.precios_catalogo = {
            "Café Arábica - 1 Kg": 18.00,
            "Café Arábica - 1/2 Kg": 10.00,
            "Café Robusta - 1 Kg": 15.00,
            "Café Robusta - 1/2 Kg": 8.50,
            "Café Libérica - 1 Kg": 19.50,
            "Café Libérica - 1/2 Kg": 11.00,
            "Café Excelsa - 1 Kg": 21.00,
            "Café Excelsa - 1/2 Kg": 12.00,
            "Sobres Azúcar Blanco (Paquete)": 3.50,
            "Sobres Azúcar Moreno (Paquete)": 4.00,
            "Removedores (x25 unidades)": 2.00,
        }

        # Archivos de persistencia
        self.json_file = "pedidos_cafeteria.json"
        self.numeros_libres = []
        self.cargar_datos()

        # Configurar grid principal (Sidebar + Contenido)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- PANEL LATERAL (Navegación y Tema) ---
        self.sidebar = ctk.CTkFrame(
            self, width=220, corner_radius=0, fg_color=("#e8ecef", "#121212")
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(7, weight=1)

        self.lbl_logo = ctk.CTkLabel(
            self.sidebar,
            text=" ☕ Cafetería\n    Express",
            font=("Segoe UI", 20, "bold"),
            text_color="#FF9800",
            justify="left",
        )
        self.lbl_logo.grid(row=0, column=0, padx=20, pady=30, sticky="w")

        self.btn_nav_pedidos = ctk.CTkButton(
            self.sidebar,
            text="📦 Gestión de Pedidos",
            command=lambda: self.cambiar_pestana("pedidos"),
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            font=("Segoe UI", 13, "bold"),
        )
        self.btn_nav_pedidos.grid(row=1, column=0, padx=15, pady=10, sticky="ew")

        self.btn_nav_detalle = ctk.CTkButton(
            self.sidebar,
            text="🛒 Historial de Ventas",
            command=lambda: self.cambiar_pestana("detalle"),
            fg_color="#37474F",
            hover_color="#263238",
            font=("Segoe UI", 13, "bold"),
        )
        self.btn_nav_detalle.grid(row=2, column=0, padx=15, pady=10, sticky="ew")

        self.btn_ficha_cliente = ctk.CTkButton(
            self.sidebar,
            text="👤 Ficha de Cliente",
            command=self.abrir_ficha_cliente,
            fg_color="#37474F",
            hover_color="#263238",
            font=("Segoe UI", 13, "bold"),
        )
        self.btn_ficha_cliente.grid(row=3, column=0, padx=15, pady=10, sticky="ew")

        self.btn_ver_clientes = ctk.CTkButton(
            self.sidebar,
            text="👥 Ver Clientes",
            command=self.abrir_ver_clientes,
            fg_color="#37474F",
            hover_color="#263238",
            font=("Segoe UI", 13, "bold"),
        )
        self.btn_ver_clientes.grid(row=4, column=0, padx=15, pady=10, sticky="ew")

        self.btn_actualizar_precios = ctk.CTkButton(
            self.sidebar,
            text="💲 Actualizar Precios",
            command=self.abrir_actualizar_precios,
            fg_color="#37474F",
            hover_color="#263238",
            font=("Segoe UI", 13, "bold"),
        )
        self.btn_actualizar_precios.grid(row=5, column=0, padx=15, pady=10, sticky="ew")

        self.btn_agenda_dia = ctk.CTkButton(
            self.sidebar,
            text="📅 Agenda del Día",
            command=self.abrir_agenda_dia,
            fg_color="#37474F",
            hover_color="#263238",
            font=("Segoe UI", 13, "bold"),
        )
        self.btn_agenda_dia.grid(row=6, column=0, padx=15, pady=10, sticky="ew")

        self.lbl_tema = ctk.CTkLabel(
            self.sidebar,
            text="Modo de Vista:",
            font=("Segoe UI", 11),
            text_color=("#455A64", "#B0BEC5"),
        )
        self.lbl_tema.grid(row=8, column=0, padx=20, pady=(10, 0), sticky="w")

        self.switch_tema = ctk.CTkSwitch(
            self.sidebar,
            text="Modo Oscuro",
            command=self.cambiar_modo,
            font=("Segoe UI", 12),
        )
        self.switch_tema.grid(row=9, column=0, padx=20, pady=(5, 20), sticky="w")
        if ctk.get_appearance_mode() == "Dark":
            self.switch_tema.select()

        # --- CONTENEDOR DE PÁGINAS ---
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.paginas = {}
        self.crear_pagina_pedidos()
        self.crear_pagina_detalle()

        self.aplicar_estilo_tema()
        self.cambiar_pestana("pedidos")

    def aplicar_estilo_tema(self):
        es_oscuro = ctk.get_appearance_mode() == "Dark"
        style = ttk.Style()
        style.theme_use("clam")

        if es_oscuro:
            self.sidebar.configure(fg_color="#121212")
            self.lbl_tema.configure(text_color="#B0BEC5")
            style.configure(
                "Treeview",
                background="#2a2a2a",
                foreground="#ffffff",
                fieldbackground="#2a2a2a",
                rowheight=28,
                font=("Segoe UI", 10),
            )
            style.configure(
                "Treeview.Heading",
                background="#333333",
                foreground="#ffffff",
                font=("Segoe UI", 11, "bold"),
            )
        else:
            self.sidebar.configure(fg_color="#e8ecef")
            self.lbl_tema.configure(text_color="#37474F")
            style.configure(
                "Treeview",
                background="#ffffff",
                foreground="#1e1e1e",
                fieldbackground="#ffffff",
                rowheight=28,
                font=("Segoe UI", 10),
            )
            style.configure(
                "Treeview.Heading",
                background="#dfe6e9",
                foreground="#1e1e1e",
                font=("Segoe UI", 11, "bold"),
            )

        style.map(
            "Treeview",
            background=[("selected", "#2E7D32")],
            foreground=[("selected", "#ffffff")],
        )

    def _clientes_limpios(self):
        return {
            k: v
            for k, v in self.datos.items()
            if k not in ("_meta_numeros_libres", "_meta_catalogo_precios")
        }

    def abrir_ficha_cliente(self):
        FichaClienteModal(
            self, self.agregar_ficha_cliente, numeros_libres=self.numeros_libres
        )

    def abrir_ver_clientes(self):
        VerClientesModal(self, self._clientes_limpios())

    def abrir_actualizar_precios(self):
        GestionPreciosModal(
            self,
            self.productos_catalogo,
            self.precios_catalogo,
            self.guardar_cambios_mercaderia,
        )

    def abrir_agenda_dia(self):
        fecha_ref = (
            self.obtener_fecha_widget(self.cal_entrega)
            if hasattr(self, "cal_entrega")
            else datetime.now().strftime("%d/%m/%Y")
        )
        AgendaDiaModal(
            self, self._clientes_limpios(), fecha_ref, self.calcular_demora_dias
        )

    def actualizar_demora_formulario(self, event=None):
        if not hasattr(self, "lbl_demora_form"):
            return
        fp = self.obtener_fecha_widget(self.cal_pedido)
        fe = self.obtener_fecha_widget(self.cal_entrega)
        demora = self.calcular_demora_dias(fp, fe)
        self.lbl_demora_form.configure(text=f"Demora: {demora}")

    def guardar_cambios_mercaderia(self, nuevo_catalogo, nuevos_precios):
        self.productos_catalogo = list(nuevo_catalogo)
        self.precios_catalogo = dict(nuevos_precios)
        self.guardar_datos()
        if self.productos_seleccionados_form:
            self.guardar_seleccion_form(self.productos_seleccionados_form)

    def agregar_ficha_cliente(self, ficha):
        nombre = ficha["nombre"]
        num_cli = ficha.get("numero_cliente", "").strip()
        if nombre not in self.datos:
            self.datos[nombre] = {"historial": []}
        elif "historial" not in self.datos[nombre]:
            self.datos[nombre]["historial"] = []

        self.datos[nombre]["ficha"] = ficha
        if num_cli and num_cli in self.numeros_libres:
            self.numeros_libres.remove(num_cli)
        self.guardar_datos()
        self.actualizar_tabla(filtro=self.entry_buscar.get().strip())
        self.actualizar_combobox_clientes()
        self.cargar_numero_libre_en_form()
        messagebox.showinfo(
            "Cliente Agregado", f"Ficha guardada correctamente para {nombre}."
        )

    def cambiar_modo(self):
        if self.switch_tema.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")
        self.aplicar_estilo_tema()

    def cambiar_pestana(self, nombre):
        for pagina in self.paginas.values():
            pagina.grid_remove()
        self.paginas[nombre].grid(sticky="nsew")

        if nombre == "pedidos":
            self.btn_nav_pedidos.configure(fg_color="#2E7D32")
            self.btn_nav_detalle.configure(fg_color="#37474F")
        else:
            self.btn_nav_pedidos.configure(fg_color="#37474F")
            self.btn_nav_detalle.configure(fg_color="#2E7D32")
            self.actualizar_combobox_clientes()

    # ==========================================
    # PÁGINA 1: REGISTRO Y VISTA PRINCIPAL
    # ==========================================
    def crear_pagina_pedidos(self):
        self.paginas["pedidos"] = ctk.CTkFrame(self.container, fg_color="transparent")
        frame = self.paginas["pedidos"]
        frame.grid_rowconfigure(3, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        lbl_titulo = ctk.CTkLabel(
            frame,
            text="Registro General de Pedidos",
            font=("Segoe UI", 22, "bold"),
            text_color="#4CAF50",
        )
        lbl_titulo.grid(row=0, column=0, pady=(0, 10), sticky="w")

        form_frame = ctk.CTkFrame(
            frame, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10
        )
        form_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        form_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.entry_cliente = ctk.CTkEntry(
            form_frame, placeholder_text="Nombre del Cliente", height=38
        )
        self.entry_cliente.grid(row=0, column=0, padx=10, pady=(15, 8), sticky="ew")
        self.entry_cliente.bind("<FocusIn>", self.avisar_numero_libre_al_cargar)

        # Almacén temporal de productos seleccionados en formulario principal
        self.productos_seleccionados_form = []

        self.btn_sel_productos_form = ctk.CTkButton(
            form_frame,
            text="📦 Seleccionar Productos...",
            command=self.abrir_selector_form,
            fg_color="#37474F",
            hover_color="#263238",
            height=38,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_sel_productos_form.grid(
            row=0, column=1, padx=10, pady=(15, 8), sticky="ew"
        )

        self.lbl_resumen_prod_form = ctk.CTkLabel(
            form_frame,
            text="Ningún producto seleccionado",
            font=("Segoe UI", 11),
            text_color="#B0BEC5",
        )
        self.lbl_resumen_prod_form.grid(
            row=0, column=2, padx=10, pady=(15, 8), sticky="w"
        )

        self.entry_total = ctk.CTkEntry(
            form_frame, placeholder_text="Total (€)", height=38
        )
        self.entry_total.grid(row=0, column=3, padx=10, pady=(15, 8), sticky="ew")

        date_frame_p = ctk.CTkFrame(form_frame, fg_color="transparent")
        date_frame_p.grid(row=1, column=0, padx=10, pady=(8, 15), sticky="ew")
        ctk.CTkLabel(
            date_frame_p, text="Fecha Pedido (DD/MM/YYYY):", font=("Segoe UI", 11)
        ).pack(anchor="w")

        if CALENDAR_AVAILABLE:
            self.cal_pedido = DateEntry(
                date_frame_p,
                width=14,
                background="darkgreen",
                foreground="white",
                borderwidth=2,
                date_pattern="dd/mm/yyyy",
            )
            self.cal_pedido.pack(fill="x", pady=2)
            self.cal_pedido.bind(
                "<<DateEntrySelected>>", self.actualizar_demora_formulario
            )
        else:
            self.cal_pedido = ctk.CTkEntry(
                date_frame_p, placeholder_text="DD/MM/YYYY", height=32
            )
            self.cal_pedido.insert(0, datetime.now().strftime("%d/%m/%Y"))
            self.cal_pedido.pack(fill="x", pady=2)
            self.cal_pedido.bind("<KeyRelease>", self.actualizar_demora_formulario)

        date_frame_e = ctk.CTkFrame(form_frame, fg_color="transparent")
        date_frame_e.grid(row=1, column=1, padx=10, pady=(8, 15), sticky="ew")
        ctk.CTkLabel(
            date_frame_e, text="Fecha Entrega (DD/MM/YYYY):", font=("Segoe UI", 11)
        ).pack(anchor="w")

        if CALENDAR_AVAILABLE:
            self.cal_entrega = DateEntry(
                date_frame_e,
                width=14,
                background="darkgreen",
                foreground="white",
                borderwidth=2,
                date_pattern="dd/mm/yyyy",
            )
            self.cal_entrega.pack(fill="x", pady=2)
            self.cal_entrega.bind(
                "<<DateEntrySelected>>", self.actualizar_demora_formulario
            )
        else:
            self.cal_entrega = ctk.CTkEntry(
                date_frame_e, placeholder_text="DD/MM/YYYY", height=32
            )
            self.cal_entrega.pack(fill="x", pady=2)
            self.cal_entrega.bind("<KeyRelease>", self.actualizar_demora_formulario)

        num_cli_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        num_cli_frame.grid(row=1, column=2, padx=10, pady=(8, 15), sticky="ew")
        ctk.CTkLabel(num_cli_frame, text="Número Cliente:", font=("Segoe UI", 11)).pack(
            anchor="w"
        )
        self.entry_num_cliente_form = ctk.CTkEntry(
            num_cli_frame, placeholder_text="Ej. CLI-001", height=32
        )
        self.entry_num_cliente_form.pack(fill="x", pady=2)
        self.cargar_numero_libre_en_form()

        self.lbl_demora_form = ctk.CTkLabel(
            num_cli_frame,
            text="Demora: 0 días",
            font=("Segoe UI", 11, "bold"),
            text_color="#FF9800",
        )
        self.lbl_demora_form.pack(anchor="w", pady=(2, 0))
        self.actualizar_demora_formulario()

        actions_sub_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        actions_sub_frame.grid(row=1, column=3, padx=10, pady=(8, 15), sticky="ew")
        actions_sub_frame.grid_columnconfigure((0, 1), weight=1)

        self.btn_registrar = ctk.CTkButton(
            actions_sub_frame,
            text="✨ Registrar",
            command=self.registrar_pedido,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            height=38,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_registrar.grid(row=0, column=0, padx=3, sticky="ew")

        self.btn_exportar = ctk.CTkButton(
            actions_sub_frame,
            text="📊 Exportar",
            command=self.exportar_datos,
            fg_color="#0288D1",
            hover_color="#01579B",
            height=38,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_exportar.grid(row=0, column=1, padx=3, sticky="ew")

        search_frame = ctk.CTkFrame(frame, fg_color="transparent")
        search_frame.grid(row=2, column=0, sticky="ew", pady=(5, 10))
        search_frame.grid_columnconfigure(0, weight=1)

        self.entry_buscar = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Buscar cliente en tiempo real...",
            height=35,
        )
        self.entry_buscar.grid(row=0, column=0, sticky="ew")
        self.entry_buscar.bind("<KeyRelease>", self.filtrar_tabla)

        self.btn_borrar = ctk.CTkButton(
            search_frame,
            text="🗑️ Borrar Seleccionado",
            command=self.borrar_pedido_seleccionado,
            fg_color="#C62828",
            hover_color="#8E0000",
            height=32,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_borrar.grid(row=1, column=0, sticky="e", pady=(8, 0))

        tabla_frame = ctk.CTkFrame(
            frame, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10
        )
        tabla_frame.grid(row=3, column=0, sticky="nsew")
        tabla_frame.grid_rowconfigure(0, weight=1)
        tabla_frame.grid_columnconfigure(0, weight=1)

        columns = (
            "Número Cliente",
            "Productos / Detalle",
            "Cant. Total",
            "Fecha Pedido",
            "Fecha Entrega",
            "Demora",
            "Total",
            "Frecuencia",
        )
        self.tree = ttk.Treeview(
            tabla_frame, columns=columns, show="tree headings", selectmode="browse"
        )

        self.tree.heading("#0", text="Cliente", anchor="w")
        self.tree.column("#0", width=155, minwidth=125, anchor="w", stretch=True)

        anchos_columnas = {
            "Número Cliente": (110, 85),
            "Productos / Detalle": (200, 140),
            "Cant. Total": (85, 70),
            "Fecha Pedido": (105, 90),
            "Fecha Entrega": (110, 90),
            "Demora": (85, 70),
            "Total": (95, 75),
            "Frecuencia": (210, 175),
        }

        for col in columns:
            w, minw = anchos_columnas.get(col, (105, 80))
            self.tree.heading(col, text=col, anchor="center")
            self.tree.column(
                col,
                width=w,
                minwidth=minw,
                anchor="center",
                stretch=(col in ("Productos / Detalle", "Frecuencia")),
            )

        scrollbar = ttk.Scrollbar(
            tabla_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        scrollbar.grid(row=0, column=1, sticky="ns", pady=10)

        self.tree.bind("<Delete>", lambda event: self.borrar_pedido_seleccionado())
        self.tree.bind("<<TreeviewSelect>>", self.insertar_cliente_seleccionado_en_form)
        self.tree.bind("<Double-1>", self.editar_numero_cliente_tabla)

        self.actualizar_tabla()

    def insertar_cliente_seleccionado_en_form(self, event=None):
        seleccion = self.tree.selection()
        if not seleccion:
            return

        item_id = seleccion[0]
        parent_id = self.tree.parent(item_id)
        if parent_id:
            item_id = parent_id

        cliente = self.tree.item(item_id, "text").strip()
        if not cliente or cliente not in self.datos:
            return

        self.entry_cliente.delete(0, "end")
        self.entry_cliente.insert(0, cliente)

        num_cli = self.datos[cliente].get("ficha", {}).get("numero_cliente", "").strip()
        if not num_cli:
            valores = self.tree.item(item_id, "values")
            if valores and valores[0] and valores[0] != "-":
                num_cli = str(valores[0]).strip()

        if hasattr(self, "entry_num_cliente_form"):
            self.entry_num_cliente_form.delete(0, "end")
            if num_cli:
                self.entry_num_cliente_form.insert(0, num_cli)
            elif self.numeros_libres:
                self.entry_num_cliente_form.insert(0, self.numeros_libres[0])

    def cargar_numero_libre_en_form(self):
        if hasattr(self, "entry_num_cliente_form"):
            self.entry_num_cliente_form.delete(0, "end")
            if self.numeros_libres:
                self.entry_num_cliente_form.insert(0, self.numeros_libres[0])

    def avisar_numero_libre_al_cargar(self, event=None):
        if self.numeros_libres and not self.entry_cliente.get().strip():
            self.cargar_numero_libre_en_form()
            libres_txt = ", ".join(self.numeros_libres)
            messagebox.showinfo(
                "Número de Cliente Libre",
                f"Tienes el número de cliente libre: {libres_txt}",
            )

    def editar_numero_cliente_tabla(self, event):
        col_id = self.tree.identify_column(event.x)
        row_id = self.tree.identify_row(event.y)
        if not row_id or col_id != "#1":
            return

        parent_id = self.tree.parent(row_id)
        if parent_id:
            return

        cliente = self.tree.item(row_id, "text")
        valores = self.tree.item(row_id, "values")
        if not cliente or not valores:
            return

        num_actual = valores[0] if valores[0] != "-" else ""
        nuevo_num = simpledialog.askstring(
            "Número Cliente",
            f"Ingresa el Número Cliente para '{cliente}':",
            initialvalue=num_actual,
            parent=self,
        )
        if nuevo_num is None:
            return

        if cliente not in self.datos:
            self.datos[cliente] = {"historial": []}
        if "ficha" not in self.datos[cliente]:
            self.datos[cliente]["ficha"] = {"nombre": cliente}

        nuevo_limpio = nuevo_num.strip()
        self.datos[cliente]["ficha"]["numero_cliente"] = nuevo_limpio
        if nuevo_limpio and nuevo_limpio in self.numeros_libres:
            self.numeros_libres.remove(nuevo_limpio)
        self.guardar_datos()
        self.actualizar_tabla(filtro=self.entry_buscar.get().strip())
        self.cargar_numero_libre_en_form()

    def borrar_pedido_seleccionado(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning(
                "Sin Selección", "Selecciona un registro en la tabla para borrarlo."
            )
            return

        item_id = seleccion[0]
        parent_id = self.tree.parent(item_id)
        if parent_id:
            item_id = parent_id

        cliente = self.tree.item(item_id, "text")
        valores = self.tree.item(item_id, "values")
        if not cliente or not valores:
            return

        fecha_p = valores[3]
        fecha_e = valores[4]
        total_txt = valores[6]

        confirmar = messagebox.askyesno(
            "Confirmar Borrado",
            f"¿Deseas borrar el pedido de '{cliente}' ({fecha_p} - {total_txt})?",
        )
        if not confirmar:
            return

        num_cli_borrado = ""
        cliente_eliminado = False

        if cliente in self.datos:
            num_cli_borrado = (
                self.datos[cliente].get("ficha", {}).get("numero_cliente", "").strip()
            )
            if not num_cli_borrado and valores[0] != "-":
                num_cli_borrado = valores[0].strip()

            historial = self.datos[cliente].get("historial", [])
            if historial:
                # Buscar coincidencia por fecha de pedido, fecha de entrega y total; si no, eliminar el último
                indice_borrar = len(historial) - 1
                for idx, ped in enumerate(historial):
                    ped_total = f"{ped.get('total', 0.0):.2f} €"
                    if (
                        ped.get("fecha_pedido", "") == fecha_p
                        and ped.get("fecha_entrega", "") == fecha_e
                        and ped_total == total_txt
                    ):
                        indice_borrar = idx
                        break

                historial.pop(indice_borrar)

                if not historial:
                    del self.datos[cliente]
                    cliente_eliminado = True

        if (
            cliente_eliminado
            and num_cli_borrado
            and num_cli_borrado not in self.numeros_libres
        ):
            self.numeros_libres.append(num_cli_borrado)

        self.guardar_datos()
        self.actualizar_tabla(filtro=self.entry_buscar.get().strip())
        self.actualizar_combobox_clientes()
        self.cargar_numero_libre_en_form()

        if cliente_eliminado and num_cli_borrado:
            messagebox.showinfo(
                "Eliminado y Número Libre",
                f"El registro de '{cliente}' se ha borrado. Al cargar otro cliente tendrás libre el número: {num_cli_borrado}.",
            )
        else:
            messagebox.showinfo(
                "Eliminado", f"El registro de '{cliente}' se ha borrado correctamente."
            )

    def abrir_selector_form(self):
        SelectorProductosModal(
            self, self.productos_catalogo, self.guardar_seleccion_form
        )

    def guardar_seleccion_form(self, seleccionados):
        self.productos_seleccionados_form = seleccionados
        total_items = sum(
            int(item["cantidad"])
            for item in seleccionados
            if item["cantidad"].isdigit()
        )
        resumen = ", ".join(
            [f"{i['cantidad']}x {i['producto']}" for i in seleccionados]
        )
        if len(resumen) > 35:
            resumen = resumen[:32] + "..."
        self.lbl_resumen_prod_form.configure(text=f"[{total_items} ítems] {resumen}")

        suma_automatica = 0.0
        for item in seleccionados:
            precio_unit = self.precios_catalogo.get(item["producto"], 0.0)
            try:
                cant_num = float(item["cantidad"])
            except ValueError:
                cant_num = 1.0
            suma_automatica += precio_unit * cant_num

        self.entry_total.delete(0, "end")
        self.entry_total.insert(0, f"{suma_automatica:.2f}")

    # ==========================================
    # PÁGINA 2: HISTORIAL DE VENTAS Y ESTADÍSTICAS
    # ==========================================
    def crear_pagina_detalle(self):
        self.paginas["detalle"] = ctk.CTkFrame(self.container, fg_color="transparent")
        frame = self.paginas["detalle"]
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        lbl_titulo = ctk.CTkLabel(
            frame,
            text="Historial Detallado de Ventas por Cliente",
            font=("Segoe UI", 22, "bold"),
            text_color="#FF9800",
        )
        lbl_titulo.grid(row=0, column=0, pady=(0, 15), sticky="w")

        content_grid = ctk.CTkFrame(frame, fg_color="transparent")
        content_grid.grid(row=1, column=0, sticky="nsew")
        content_grid.grid_rowconfigure(0, weight=1)
        content_grid.grid_columnconfigure(0, weight=320)  # Panel izquierdo más compacto
        content_grid.grid_columnconfigure(
            1, weight=1
        )  # Panel derecho expandible para la tabla

        # --- PANEL IZQUIERDO: SELECCIÓN Y RESUMEN ---
        left_panel = ctk.CTkFrame(
            content_grid, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10
        )
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_panel.grid_rowconfigure(4, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            left_panel, text="Seleccionar Cliente", font=("Segoe UI", 14, "bold")
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self.combo_clientes = ctk.CTkComboBox(
            left_panel,
            values=["Sin clientes"],
            height=35,
            command=self.cargar_detalle_cliente,
        )
        self.combo_clientes.grid(row=1, column=0, padx=15, pady=5, sticky="ew")

        # Tarjeta de Frecuencia / Estado
        freq_frame = ctk.CTkFrame(
            left_panel, fg_color=("#f9f9f9", "#252525"), corner_radius=8
        )
        freq_frame.grid(row=2, column=0, padx=15, pady=15, sticky="ew")
        freq_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            freq_frame, text="Estado de Frecuencia:", font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=10, pady=(10, 2))
        self.lbl_semaforo = ctk.CTkLabel(
            freq_frame,
            text="● SIN DATOS",
            font=("Segoe UI", 13, "bold"),
            text_color="gray",
        )
        self.lbl_semaforo.pack(anchor="w", padx=10, pady=(0, 10))

        # Métricas resumidas adicionales
        stats_frame = ctk.CTkFrame(
            left_panel, fg_color=("#f9f9f9", "#252525"), corner_radius=8
        )
        stats_frame.grid(row=3, column=0, padx=15, pady=(0, 15), sticky="ew")
        stats_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            stats_frame, text="Resumen General:", font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=10, pady=(10, 2))
        self.lbl_total_gastado = ctk.CTkLabel(
            stats_frame,
            text="Total Historial: 0.00 €",
            font=("Segoe UI", 11),
            text_color="#B0BEC5",
        )
        self.lbl_total_gastado.pack(anchor="w", padx=10, pady=(0, 10))

        # Botón de Ticket abajo
        self.btn_ticket = ctk.CTkButton(
            left_panel,
            text="📄 Generar Ticket de Compra (TXT)",
            command=self.generar_ticket,
            fg_color="#0288D1",
            hover_color="#01579B",
            height=38,
            font=("Segoe UI", 12, "bold"),
        )
        self.btn_ticket.grid(row=4, column=0, padx=15, pady=15, sticky="s")

        # --- PANEL DERECHO: TABLA DE HISTORIAL DE COMPRAS ---
        right_panel = ctk.CTkFrame(
            content_grid, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10
        )
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right_panel.grid_rowconfigure(1, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            right_panel,
            text="Historial de Transacciones y Compras",
            font=("Segoe UI", 14, "bold"),
        ).grid(row=0, column=0, padx=15, pady=(15, 10), sticky="w")

        hist_columns = (
            "Productos / Detalle",
            "Cant.",
            "Fecha Pedido",
            "Fecha Entrega",
            "Demora",
            "Total (€)",
        )
        self.tree_historial = ttk.Treeview(
            right_panel, columns=hist_columns, show="headings", selectmode="browse"
        )

        for col in hist_columns:
            self.tree_historial.heading(col, text=col)
            self.tree_historial.column(col, width=105, anchor="center")

        scrollbar_h = ttk.Scrollbar(
            right_panel, orient="vertical", command=self.tree_historial.yview
        )
        self.tree_historial.configure(yscrollcommand=scrollbar_h.set)

        self.tree_historial.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        scrollbar_h.grid(row=1, column=1, sticky="ns", pady=(0, 15))

    # ==========================================
    # LÓGICA DE NEGOCIO Y PERSISTENCIA
    # ==========================================
    def cargar_datos(self):
        if os.path.exists(self.json_file):
            try:
                with open(self.json_file, "r", encoding="utf-8") as f:
                    self.datos = json.load(f)
                libres = self.datos.pop("_meta_numeros_libres", [])
                if isinstance(libres, list):
                    self.numeros_libres = [str(x) for x in libres if str(x).strip()]
                cat_guardado = self.datos.pop("_meta_catalogo_precios", None)
                if isinstance(cat_guardado, dict):
                    lista_cat = cat_guardado.get("catalogo")
                    mapa_precios = cat_guardado.get("precios")
                    if isinstance(lista_cat, list) and lista_cat:
                        self.productos_catalogo = [
                            str(x) for x in lista_cat if str(x).strip()
                        ]
                    if isinstance(mapa_precios, dict) and mapa_precios:
                        self.precios_catalogo = {
                            str(k): float(v) for k, v in mapa_precios.items()
                        }
            except Exception:
                self.datos = {}
        else:
            self.datos = {}

    def guardar_datos(self):
        try:
            payload = dict(self.datos)
            if self.numeros_libres:
                payload["_meta_numeros_libres"] = self.numeros_libres
            payload["_meta_catalogo_precios"] = {
                "catalogo": self.productos_catalogo,
                "precios": self.precios_catalogo,
            }
            with open(self.json_file, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo JSON: {e}")

    def calcular_frecuencia(self, num_pedidos):
        if num_pedidos >= 5:
            return "Cliente Frecuente (VIP)", "#4CAF50"
        elif 2 <= num_pedidos <= 4:
            return "Cliente Regular", "#FFEB3B"
        else:
            return "Cliente Nuevo", "#F44336"

    def calcular_demora_dias(self, fecha_p_str, fecha_e_str):
        try:
            d1 = datetime.strptime(fecha_p_str.strip(), "%d/%m/%Y")
            d2 = datetime.strptime(fecha_e_str.strip(), "%d/%m/%Y")
            diff = (d2 - d1).days
            if diff < 0:
                return "0 días"
            return f"{diff} día{'s' if diff != 1 else ''}"
        except ValueError:
            return fecha_e_str

    def obtener_fecha_widget(self, widget):
        if CALENDAR_AVAILABLE and isinstance(widget, DateEntry):
            return widget.get_date().strftime("%d/%m/%Y")
        else:
            return widget.get().strip()

    def registrar_pedido(self):
        nombre = self.entry_cliente.get().strip()
        num_cli_manual = self.entry_num_cliente_form.get().strip()
        fecha_p = self.obtener_fecha_widget(self.cal_pedido)
        fecha_e = self.obtener_fecha_widget(self.cal_entrega)
        total = self.entry_total.get().strip()

        if (
            not nombre
            or not fecha_p
            or not fecha_e
            or not total
            or not self.productos_seleccionados_form
        ):
            messagebox.showwarning(
                "Campos Incompletos",
                "Completa todos los campos y selecciona al menos un producto.",
            )
            return

        try:
            total_float = float(total)
        except ValueError:
            messagebox.showerror(
                "Valor Inválido", "El total del pedido debe ser un número válido."
            )
            return

        if nombre not in self.datos:
            self.datos[nombre] = {"historial": []}

        if "historial" not in self.datos[nombre]:
            self.datos[nombre]["historial"] = []

        if num_cli_manual:
            if "ficha" not in self.datos[nombre]:
                self.datos[nombre]["ficha"] = {"nombre": nombre}
            self.datos[nombre]["ficha"]["numero_cliente"] = num_cli_manual
            if num_cli_manual in self.numeros_libres:
                self.numeros_libres.remove(num_cli_manual)

        nuevo_pedido = {
            "productos": self.productos_seleccionados_form,
            "fecha_pedido": fecha_p,
            "fecha_entrega": fecha_e,
            "total": total_float,
        }

        self.datos[nombre]["historial"].append(nuevo_pedido)
        self.guardar_datos()
        self.actualizar_tabla()

        self.entry_cliente.delete(0, "end")
        self.entry_num_cliente_form.delete(0, "end")
        self.entry_total.delete(0, "end")
        self.productos_seleccionados_form = []
        self.lbl_resumen_prod_form.configure(text="Ningún producto seleccionado")
        self.cargar_numero_libre_en_form()
        self.actualizar_demora_formulario()

        messagebox.showinfo("Éxito", f"Pedido registrado correctamente para {nombre}.")

    def actualizar_tabla(self, filtro=""):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for cliente, info in self.datos.items():
            if filtro and filtro.lower() not in cliente.lower():
                continue

            num_cliente = info.get("ficha", {}).get("numero_cliente", "").strip() or "-"
            historial = info.get("historial", [])
            num_pedidos = len(historial)
            frecuencia_txt, _ = self.calcular_frecuencia(num_pedidos)

            if historial:
                ultimo = historial[-1]
                fecha_p = ultimo.get("fecha_pedido", "")
                fecha_e = ultimo.get("fecha_entrega", "")
                demora = self.calcular_demora_dias(fecha_p, fecha_e)
                total = f"{ultimo.get('total', 0.0):.2f} €"

                if "productos" in ultimo and ultimo["productos"]:
                    prods = ultimo["productos"]
                    cant_total = sum(
                        int(p["cantidad"])
                        for p in prods
                        if str(p["cantidad"]).isdigit()
                    )
                    resumen_prod = (
                        f"Ver {len(prods)} producto{'s' if len(prods) != 1 else ''} ▾"
                    )
                    parent_id = self.tree.insert(
                        "",
                        "end",
                        text=cliente,
                        values=(
                            num_cliente,
                            resumen_prod,
                            cant_total,
                            fecha_p,
                            fecha_e,
                            demora,
                            total,
                            frecuencia_txt,
                        ),
                        open=False,
                    )
                    for item in prods:
                        cant_item = str(item.get("cantidad", "1"))
                        nombre_prod = str(item.get("producto", ""))
                        subtotal_item = self.precios_catalogo.get(nombre_prod, 0.0) * (
                            float(cant_item)
                            if cant_item.replace(".", "", 1).isdigit()
                            else 1.0
                        )
                        subtotal_txt = (
                            f"{subtotal_item:.2f} €" if subtotal_item > 0 else "-"
                        )
                        self.tree.insert(
                            parent_id,
                            "end",
                            text=f"   ↳ {nombre_prod}",
                            values=(
                                "",
                                nombre_prod,
                                cant_item,
                                fecha_p,
                                fecha_e,
                                demora,
                                subtotal_txt,
                                "",
                            ),
                        )
                else:
                    producto_str = f"{ultimo.get('cantidad', '1')}x {ultimo.get('producto', 'Café')}"
                    cant_total = ultimo.get("cantidad", "1")
                    self.tree.insert(
                        "",
                        "end",
                        text=cliente,
                        values=(
                            num_cliente,
                            producto_str,
                            cant_total,
                            fecha_p,
                            fecha_e,
                            demora,
                            total,
                            frecuencia_txt,
                        ),
                    )
            else:
                self.tree.insert(
                    "",
                    "end",
                    text=cliente,
                    values=(
                        num_cliente,
                        "-",
                        "-",
                        "-",
                        "-",
                        "-",
                        "0.00 €",
                        frecuencia_txt,
                    ),
                )

    def filtrar_tabla(self, event):
        texto_busqueda = self.entry_buscar.get().strip()
        self.actualizar_tabla(filtro=texto_busqueda)

    def actualizar_combobox_clientes(self):
        clientes = list(self.datos.keys())
        if clientes:
            self.combo_clientes.configure(values=clientes)
            if self.combo_clientes.get() not in clientes:
                self.combo_clientes.set(clientes[0])
                self.cargar_detalle_cliente(clientes[0])
            else:
                self.cargar_detalle_cliente(self.combo_clientes.get())
        else:
            self.combo_clientes.configure(values=["Sin clientes"])
            self.combo_clientes.set("Sin clientes")
            self.lbl_semaforo.configure(text="● SIN DATOS", text_color="gray")
            self.lbl_total_gastado.configure(text="Total Historial: 0.00 €")
            for row in self.tree_historial.get_children():
                self.tree_historial.delete(row)

    def cargar_detalle_cliente(self, cliente):
        if cliente not in self.datos or cliente == "Sin clientes":
            return

        info = self.datos[cliente]
        historial = info.get("historial", [])

        num_pedidos = len(historial)
        texto_freq, color_freq = self.calcular_frecuencia(num_pedidos)
        self.lbl_semaforo.configure(text=f"● {texto_freq}", text_color=color_freq)

        # Calcular total acumulado del cliente
        total_acumulado = sum(p.get("total", 0.0) for p in historial)
        self.lbl_total_gastado.configure(
            text=f"Total Historial: {total_acumulado:.2f} € ({num_pedidos} pedidos)"
        )

        for row in self.tree_historial.get_children():
            self.tree_historial.delete(row)

        for pedido in historial:
            f_p = pedido.get("fecha_pedido", "")
            f_e = pedido.get("fecha_entrega", "")
            demora = self.calcular_demora_dias(f_p, f_e)

            if "productos" in pedido:
                prods_desc = ", ".join(
                    [f"{p['cantidad']}x {p['producto']}" for p in pedido["productos"]]
                )
                cant_desc = sum(
                    int(p["cantidad"])
                    for p in pedido["productos"]
                    if p["cantidad"].isdigit()
                )
            else:
                prods_desc = pedido.get("producto", "Café")
                cant_desc = pedido.get("cantidad", "1")

            self.tree_historial.insert(
                "",
                "end",
                values=(
                    prods_desc,
                    cant_desc,
                    f_p,
                    f_e,
                    demora,
                    f"{pedido.get('total', 0.0):.2f} €",
                ),
            )

    def generar_ticket(self):
        cliente = self.combo_clientes.get()
        if not cliente or cliente == "Sin clientes":
            messagebox.showwarning(
                "Aviso", "Selecciona un cliente para generar su ticket."
            )
            return

        info = self.datos.get(cliente, {})
        historial = info.get("historial", [])

        if not historial:
            messagebox.showwarning(
                "Sin Datos",
                "El cliente seleccionado no tiene registros en su historial.",
            )
            return

        nombre_archivo = f"ticket_{cliente.replace(' ', '_')}.txt"
        ultimo_pedido = historial[-1]

        try:
            with open(nombre_archivo, "w", encoding="utf-8") as f:
                f.write("=" * 40 + "\n")
                f.write("       ☕ CAFETERÍA EXPRESS ☕       \n")
                f.write("        COMPROBANTE DE PEDIDO        \n")
                f.write("=" * 40 + "\n")
                f.write(f"Fecha emisión: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
                f.write(f"Cliente: {cliente}\n")
                f.write(f"Fecha Pedido: {ultimo_pedido.get('fecha_pedido', '')}\n")
                f.write(f"Fecha Entrega: {ultimo_pedido.get('fecha_entrega', '')}\n")
                f.write(f"Total del Pedido: {ultimo_pedido.get('total', 0.0):.2f} €\n")
                f.write("-" * 40 + "\n")
                f.write("DETALLE DE PRODUCTOS (ÚLTIMO PEDIDO):\n")

                productos = ultimo_pedido.get("productos", [])
                if productos:
                    for item in productos:
                        f.write(f" - {item['cantidad']}x {item['producto']}\n")
                else:
                    f.write(" (Sin productos registrados)\n")

                f.write("=" * 40 + "\n")
                f.write("    ¡Gracias por su preferencia!    \n")
                f.write("=" * 40 + "\n")

            messagebox.showinfo(
                "Ticket Generado",
                f"El ticket se ha guardado correctamente como:\n• {nombre_archivo}",
            )
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el ticket: {e}")

    def exportar_datos(self):
        if not self.datos:
            messagebox.showwarning("Sin Datos", "No hay registros para exportar.")
            return

        if EXCEL_AVAILABLE:
            try:
                lista_plana = []
                for cliente, info in self.datos.items():
                    num_cliente = info.get("ficha", {}).get("numero_cliente", "")
                    for h in info.get("historial", []):
                        f_p = h.get("fecha_pedido", "")
                        f_e = h.get("fecha_entrega", "")

                        if "productos" in h:
                            prods_str = ", ".join(
                                [
                                    f"{p['cantidad']}x {p['producto']}"
                                    for p in h["productos"]
                                ]
                            )
                        else:
                            prods_str = h.get("producto", "")

                        lista_plana.append(
                            {
                                "Cliente": cliente,
                                "Número Cliente": num_cliente,
                                "Productos / Detalle": prods_str,
                                "Fecha Pedido": f_p,
                                "Fecha Entrega": f_e,
                                "Demora Total": self.calcular_demora_dias(f_p, f_e),
                                "Total Pedido (€)": h.get("total"),
                                "Total Historial Pedidos": len(
                                    info.get("historial", [])
                                ),
                            }
                        )
                df = pd.DataFrame(lista_plana)
                excel_file = "reporte_pedidos_cafeteria.xlsx"
                df.to_excel(excel_file, index=False)
                messagebox.showinfo(
                    "Exportación Exitosa",
                    f"Datos exportados correctamente a:\n• {self.json_file}\n• {excel_file}",
                )
                return
            except Exception as e:
                print(f"Error exportando a Excel: {e}")

        messagebox.showinfo(
            "Exportación Exitosa",
            f"Datos respaldados correctamente en:\n• {self.json_file}",
        )


if __name__ == "__main__":
    app = App()
    app.mainloop()
