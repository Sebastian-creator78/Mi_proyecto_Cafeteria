import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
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

        ctk.CTkLabel(self, text="Seleccione los productos y cantidades:", font=("Segoe UI", 14, "bold")).pack(pady=(15, 10))

        # Contenedor scrollable para los productos
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent", width=440, height=360)
        self.scroll_frame.pack(padx=15, pady=5, fill="both", expand=True)

        for prod in productos_catalogo:
            row_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=4)

            var_check = ctk.BooleanVar(value=False)
            chk = ctk.CTkCheckBox(row_frame, text=prod, variable=var_check, font=("Segoe UI", 11))
            chk.pack(side="left", padx=5)

            entry_cant = ctk.CTkEntry(row_frame, width=60, height=28, placeholder_text="Cant")
            entry_cant.insert(0, "1")
            entry_cant.pack(side="right", padx=5)

            self.vars_productos[prod] = (var_check, entry_cant)

        # Botón aceptar
        self.btn_aceptar = ctk.CTkButton(
            self, text="✅ Confirmar Selección", command=self.confirmar,
            fg_color="#2E7D32", hover_color="#1B5E20", height=38, font=("Segoe UI", 12, "bold")
        )
        self.btn_aceptar.pack(pady=15)

    def confirmar(self):
        seleccionados = []
        for prod, (var, entry) in self.vars_productos.items():
            if var.get():
                cant = entry.get().strip() or "1"
                seleccionados.append({"producto": prod, "cantidad": cant})
        
        if not seleccionados:
            messagebox.showwarning("Aviso", "Debes seleccionar al menos un producto.", parent=self)
            return

        self.callback_guardar(seleccionados)
        self.destroy()


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Cafetería Express ☕ - Gestión Avanzada de Pedidos")
        self.geometry("1150x780")
        self.minsize(1000, 720)

        # Archivos de persistencia
        self.json_file = "pedidos_cafeteria.json"
        self.cargar_datos()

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
            "Removedores (x25 unidades)"
        ]

        # Configurar grid principal (Sidebar + Contenido)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- PANEL LATERAL (Navegación y Tema) ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=("#2b2b2b", "#121212"))
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(4, weight=1)

        self.lbl_logo = ctk.CTkLabel(
            self.sidebar, 
            text=" ☕ Cafetería\n    Express", 
            font=("Segoe UI", 20, "bold"),
            text_color="#FF9800",
            justify="left"
        )
        self.lbl_logo.grid(row=0, column=0, padx=20, pady=30, sticky="w")

        self.btn_nav_pedidos = ctk.CTkButton(
            self.sidebar, text="📦 Gestión de Pedidos", 
            command=lambda: self.cambiar_pestana("pedidos"),
            fg_color="#2E7D32", hover_color="#1B5E20", font=("Segoe UI", 13, "bold")
        )
        self.btn_nav_pedidos.grid(row=1, column=0, padx=15, pady=10, sticky="ew")

        self.btn_nav_detalle = ctk.CTkButton(
            self.sidebar, text="🛒 Historial de Ventas", 
            command=lambda: self.cambiar_pestana("detalle"),
            fg_color="#37474F", hover_color="#263238", font=("Segoe UI", 13, "bold")
        )
        self.btn_nav_detalle.grid(row=2, column=0, padx=15, pady=10, sticky="ew")

        self.lbl_tema = ctk.CTkLabel(self.sidebar, text="Modo de Vista:", font=("Segoe UI", 11), text_color="#B0BEC5")
        self.lbl_tema.grid(row=5, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.switch_tema = ctk.CTkSwitch(
            self.sidebar, text="Modo Oscuro", 
            command=self.cambiar_modo, font=("Segoe UI", 12)
        )
        self.switch_tema.grid(row=6, column=0, padx=20, pady=(5, 20), sticky="w")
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

        self.cambiar_pestana("pedidos")

    def cambiar_modo(self):
        if self.switch_tema.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")

    def cambiar_pestana(self, nombre):
        for pagina in self.paginas.values():
            pagina.grid_remove()
        self.paginas[nombre].grid()
        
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

        lbl_titulo = ctk.CTkLabel(frame, text="Registro General de Pedidos", font=("Segoe UI", 22, "bold"), text_color="#4CAF50")
        lbl_titulo.grid(row=0, column=0, pady=(0, 10), sticky="w")

        form_frame = ctk.CTkFrame(frame, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10)
        form_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        form_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.entry_cliente = ctk.CTkEntry(form_frame, placeholder_text="Nombre del Cliente", height=38)
        self.entry_cliente.grid(row=0, column=0, padx=10, pady=(15, 8), sticky="ew")

        # Almacén temporal de productos seleccionados en formulario principal
        self.productos_seleccionados_form = []

        self.btn_sel_productos_form = ctk.CTkButton(
            form_frame, text="📦 Seleccionar Productos...", command=self.abrir_selector_form,
            fg_color="#37474F", hover_color="#263238", height=38, font=("Segoe UI", 12, "bold")
        )
        self.btn_sel_productos_form.grid(row=0, column=1, padx=10, pady=(15, 8), sticky="ew")

        self.lbl_resumen_prod_form = ctk.CTkLabel(form_frame, text="Ningún producto seleccionado", font=("Segoe UI", 11), text_color="#B0BEC5")
        self.lbl_resumen_prod_form.grid(row=0, column=2, padx=10, pady=(15, 8), sticky="w")

        self.entry_total = ctk.CTkEntry(form_frame, placeholder_text="Total (€)", height=38)
        self.entry_total.grid(row=0, column=3, padx=10, pady=(15, 8), sticky="ew")

        date_frame_p = ctk.CTkFrame(form_frame, fg_color="transparent")
        date_frame_p.grid(row=1, column=0, padx=10, pady=(8, 15), sticky="ew")
        ctk.CTkLabel(date_frame_p, text="Fecha Pedido (DD/MM/YYYY):", font=("Segoe UI", 11)).pack(anchor="w")
        
        if CALENDAR_AVAILABLE:
            self.cal_pedido = DateEntry(date_frame_p, width=14, background='darkgreen', foreground='white', borderwidth=2, date_pattern='dd/mm/yyyy')
            self.cal_pedido.pack(fill="x", pady=2)
        else:
            self.cal_pedido = ctk.CTkEntry(date_frame_p, placeholder_text="DD/MM/YYYY", height=32)
            self.cal_pedido.insert(0, datetime.now().strftime("%d/%m/%Y"))
            self.cal_pedido.pack(fill="x", pady=2)

        date_frame_e = ctk.CTkFrame(form_frame, fg_color="transparent")
        date_frame_e.grid(row=1, column=1, padx=10, pady=(8, 15), sticky="ew")
        ctk.CTkLabel(date_frame_e, text="Fecha Entrega (DD/MM/YYYY):", font=("Segoe UI", 11)).pack(anchor="w")
        
        if CALENDAR_AVAILABLE:
            self.cal_entrega = DateEntry(date_frame_e, width=14, background='darkgreen', foreground='white', borderwidth=2, date_pattern='dd/mm/yyyy')
            self.cal_entrega.pack(fill="x", pady=2)
        else:
            self.cal_entrega = ctk.CTkEntry(date_frame_e, placeholder_text="DD/MM/YYYY", height=32)
            self.cal_entrega.pack(fill="x", pady=2)

        actions_sub_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        actions_sub_frame.grid(row=1, column=2, columnspan=2, padx=10, pady=(8, 15), sticky="ew")
        actions_sub_frame.grid_columnconfigure((0, 1), weight=1)

        self.btn_registrar = ctk.CTkButton(
            actions_sub_frame, text="✨ Registrar", command=self.registrar_pedido,
            fg_color="#2E7D32", hover_color="#1B5E20", height=38, font=("Segoe UI", 12, "bold")
        )
        self.btn_registrar.grid(row=0, column=0, padx=3, sticky="ew")

        self.btn_exportar = ctk.CTkButton(
            actions_sub_frame, text="📊 Exportar", command=self.exportar_datos,
            fg_color="#0288D1", hover_color="#01579B", height=38, font=("Segoe UI", 12, "bold")
        )
        self.btn_exportar.grid(row=0, column=1, padx=3, sticky="ew")

        search_frame = ctk.CTkFrame(frame, fg_color="transparent")
        search_frame.grid(row=2, column=0, sticky="ew", pady=(5, 10))
        search_frame.grid_columnconfigure(0, weight=1)

        self.entry_buscar = ctk.CTkEntry(search_frame, placeholder_text="🔍 Buscar cliente en tiempo real...", height=35)
        self.entry_buscar.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.entry_buscar.bind("<KeyRelease>", self.filtrar_tabla)

        tabla_frame = ctk.CTkFrame(frame, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10)
        tabla_frame.grid(row=3, column=0, sticky="nsew")
        tabla_frame.grid_rowconfigure(0, weight=1)
        tabla_frame.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2a2a2a", foreground="#ffffff", fieldbackground="#2a2a2a", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#333333", foreground="#ffffff", font=("Segoe UI", 11, "bold"))
        style.map("Treeview", background=[('selected', '#2E7D32')])

        columns = ("Cliente", "Productos / Detalle", "Cant. Total", "Fecha Pedido", "Fecha Entrega", "Demora", "Total", "Frecuencia")
        self.tree = ttk.Treeview(tabla_frame, columns=columns, show='headings', selectmode="browse")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=105, anchor="center")

        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        scrollbar.grid(row=0, column=1, sticky="ns", pady=10)

        self.actualizar_tabla()

    def abrir_selector_form(self):
        SelectorProductosModal(self, self.productos_catalogo, self.guardar_seleccion_form)

    def guardar_seleccion_form(self, seleccionados):
        self.productos_seleccionados_form = seleccionados
        total_items = sum(int(item['cantidad']) for item in seleccionados if item['cantidad'].isdigit())
        resumen = ", ".join([f"{i['cantidad']}x {i['producto']}" for i in seleccionados])
        if len(resumen) > 35:
            resumen = resumen[:32] + "..."
        self.lbl_resumen_prod_form.configure(text=f"[{total_items} ítems] {resumen}")

    # ==========================================
    # PÁGINA 2: HISTORIAL DE VENTAS Y ESTADÍSTICAS
    # ==========================================
    def crear_pagina_detalle(self):
        self.paginas["detalle"] = ctk.CTkFrame(self.container, fg_color="transparent")
        frame = self.paginas["detalle"]
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        lbl_titulo = ctk.CTkLabel(frame, text="Historial Detallado de Ventas por Cliente", font=("Segoe UI", 22, "bold"), text_color="#FF9800")
        lbl_titulo.grid(row=0, column=0, pady=(0, 15), sticky="w")

        content_grid = ctk.CTkFrame(frame, fg_color="transparent")
        content_grid.grid(row=1, column=0, sticky="nsew")
        content_grid.grid_rowconfigure(0, weight=1)
        content_grid.grid_columnconfigure(0, weight=320)  # Panel izquierdo más compacto
        content_grid.grid_columnconfigure(1, weight=1)   # Panel derecho expandible para la tabla

        # --- PANEL IZQUIERDO: SELECCIÓN Y RESUMEN ---
        left_panel = ctk.CTkFrame(content_grid, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_panel.grid_rowconfigure(4, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left_panel, text="Seleccionar Cliente", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")
        
        self.combo_clientes = ctk.CTkComboBox(left_panel, values=["Sin clientes"], height=35, command=self.cargar_detalle_cliente)
        self.combo_clientes.grid(row=1, column=0, padx=15, pady=5, sticky="ew")

        # Tarjeta de Frecuencia / Estado
        freq_frame = ctk.CTkFrame(left_panel, fg_color=("#f9f9f9", "#252525"), corner_radius=8)
        freq_frame.grid(row=2, column=0, padx=15, pady=15, sticky="ew")
        freq_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(freq_frame, text="Estado de Frecuencia:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=10, pady=(10, 2))
        self.lbl_semaforo = ctk.CTkLabel(freq_frame, text="● SIN DATOS", font=("Segoe UI", 13, "bold"), text_color="gray")
        self.lbl_semaforo.pack(anchor="w", padx=10, pady=(0, 10))

        # Métricas resumidas adicionales
        stats_frame = ctk.CTkFrame(left_panel, fg_color=("#f9f9f9", "#252525"), corner_radius=8)
        stats_frame.grid(row=3, column=0, padx=15, pady=(0, 15), sticky="ew")
        stats_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(stats_frame, text="Resumen General:", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=10, pady=(10, 2))
        self.lbl_total_gastado = ctk.CTkLabel(stats_frame, text="Total Historial: 0.00 €", font=("Segoe UI", 11), text_color="#B0BEC5")
        self.lbl_total_gastado.pack(anchor="w", padx=10, pady=(0, 10))

        # Botón de Ticket abajo
        self.btn_ticket = ctk.CTkButton(
            left_panel, text="📄 Generar Ticket de Compra (TXT)", command=self.generar_ticket,
            fg_color="#0288D1", hover_color="#01579B", height=38, font=("Segoe UI", 12, "bold")
        )
        self.btn_ticket.grid(row=4, column=0, padx=15, pady=15, sticky="s")

        # --- PANEL DERECHO: TABLA DE HISTORIAL DE COMPRAS ---
        right_panel = ctk.CTkFrame(content_grid, fg_color=("#ffffff", "#1e1e1e"), corner_radius=10)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right_panel.grid_rowconfigure(1, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(right_panel, text="Historial de Transacciones y Compras", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, padx=15, pady=(15, 10), sticky="w")

        hist_columns = ("Productos / Detalle", "Cant.", "Fecha Pedido", "Fecha Entrega", "Demora", "Total (€)")
        self.tree_historial = ttk.Treeview(right_panel, columns=hist_columns, show='headings', selectmode="browse")
        
        for col in hist_columns:
            self.tree_historial.heading(col, text=col)
            self.tree_historial.column(col, width=105, anchor="center")

        scrollbar_h = ttk.Scrollbar(right_panel, orient="vertical", command=self.tree_historial.yview)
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
            except Exception:
                self.datos = {}
        else:
            self.datos = {}

    def guardar_datos(self):
        try:
            with open(self.json_file, "w", encoding="utf-8") as f:
                json.dump(self.datos, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo JSON: {e}")

    def calcular_frecuencia(self, num_pedidos):
        if num_pedidos >= 5:
            return "🟢 Cliente Frecuente (VIP)", "#4CAF50"
        elif 2 <= num_pedidos <= 4:
            return "🟡 Cliente Regular", "#FFEB3B"
        else:
            return "🔴 Cliente Nuevo / Esporádico", "#F44336"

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
        fecha_p = self.obtener_fecha_widget(self.cal_pedido)
        fecha_e = self.obtener_fecha_widget(self.cal_entrega)
        total = self.entry_total.get().strip()

        if not nombre or not fecha_p or not fecha_e or not total or not self.productos_seleccionados_form:
            messagebox.showwarning("Campos Incompletos", "Completa todos los campos y selecciona al menos un producto.")
            return

        try:
            total_float = float(total)
        except ValueError:
            messagebox.showerror("Valor Inválido", "El total del pedido debe ser un número válido.")
            return

        if nombre not in self.datos:
            self.datos[nombre] = {
                "historial": []
            }

        nuevo_pedido = {
            "productos": self.productos_seleccionados_form,
            "fecha_pedido": fecha_p,
            "fecha_entrega": fecha_e,
            "total": total_float
        }

        # Asegurar compatibilidad si el JSON viejo usaba otra estructura
        if "historial" not in self.datos[nombre]:
            self.datos[nombre]["historial"] = []

        self.datos[nombre]["historial"].append(nuevo_pedido)
        self.guardar_datos()
        self.actualizar_tabla()

        self.entry_cliente.delete(0, 'end')
        self.entry_total.delete(0, 'end')
        self.productos_seleccionados_form = []
        self.lbl_resumen_prod_form.configure(text="Ningún producto seleccionado")

        messagebox.showinfo("Éxito", f"Pedido registrado correctamente para {nombre}.")

    def actualizar_tabla(self, filtro=""):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for cliente, info in self.datos.items():
            if filtro and filtro.lower() not in cliente.lower():
                continue

            historial = info.get("historial", [])
            num_pedidos = len(historial)
            if historial:
                ultimo = historial[-1]
                
                if "productos" in ultimo:
                    prods = ultimo["productos"]
                    producto_str = ", ".join([f"{p['cantidad']}x {p['producto']}" for p in prods])
                    cant_total = sum(int(p['cantidad']) for p in prods if p['cantidad'].isdigit())
                else:
                    producto_str = f"{ultimo.get('cantidad', '1')}x {ultimo.get('producto', 'Café')}"
                    cant_total = ultimo.get('cantidad', '1')

                fecha_p = ultimo.get("fecha_pedido", "")
                fecha_e = ultimo.get("fecha_entrega", "")
                demora = self.calcular_demora_dias(fecha_p, fecha_e)
                total = f"{ultimo.get('total', 0.0):.2f} €"
            else:
                producto_str, cant_total, fecha_p, fecha_e, demora, total = "-", "-", "-", "-", "-", "0.00 €"

            frecuencia_txt, _ = self.calcular_frecuencia(num_pedidos)
            self.tree.insert("", "end", values=(cliente, producto_str, cant_total, fecha_p, fecha_e, demora, total, frecuencia_txt))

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
        self.lbl_total_gastado.configure(text=f"Total Historial: {total_acumulado:.2f} € ({num_pedidos} pedidos)")

        for row in self.tree_historial.get_children():
            self.tree_historial.delete(row)

        for pedido in historial:
            f_p = pedido.get("fecha_pedido", "")
            f_e = pedido.get("fecha_entrega", "")
            demora = self.calcular_demora_dias(f_p, f_e)
            
            if "productos" in pedido:
                prods_desc = ", ".join([f"{p['cantidad']}x {p['producto']}" for p in pedido["productos"]])
                cant_desc = sum(int(p['cantidad']) for p in pedido["productos"] if p['cantidad'].isdigit())
            else:
                prods_desc = pedido.get("producto", "Café")
                cant_desc = pedido.get("cantidad", "1")

            self.tree_historial.insert("", "end", values=(
                prods_desc,
                cant_desc,
                f_p,
                f_e,
                demora,
                f"{pedido.get('total', 0.0):.2f} €"
            ))

    def generar_ticket(self):
        cliente = self.combo_clientes.get()
        if not cliente or cliente == "Sin clientes":
            messagebox.showwarning("Aviso", "Selecciona un cliente para generar su ticket.")
            return

        info = self.datos.get(cliente, {})
        historial = info.get("historial", [])

        if not historial:
            messagebox.showwarning("Sin Datos", "El cliente seleccionado no tiene registros en su historial.")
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

            messagebox.showinfo("Ticket Generado", f"El ticket se ha guardado correctamente como:\n• {nombre_archivo}")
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
                    for h in info.get("historial", []):
                        f_p = h.get("fecha_pedido", "")
                        f_e = h.get("fecha_entrega", "")
                        
                        if "productos" in h:
                            prods_str = ", ".join([f"{p['cantidad']}x {p['producto']}" for p in h["productos"]])
                        else:
                            prods_str = h.get("producto", "")

                        lista_plana.append({
                            "Cliente": cliente,
                            "Productos / Detalle": prods_str,
                            "Fecha Pedido": f_p,
                            "Fecha Entrega": f_e,
                            "Demora Total": self.calcular_demora_dias(f_p, f_e),
                            "Total Pedido (€)": h.get("total"),
                            "Total Historial Pedidos": len(info.get("historial", []))
                        })
                df = pd.DataFrame(lista_plana)
                excel_file = "reporte_pedidos_cafeteria.xlsx"
                df.to_excel(excel_file, index=False)
                messagebox.showinfo("Exportación Exitosa", f"Datos exportados correctamente a:\n• {self.json_file}\n• {excel_file}")
                return
            except Exception as e:
                print(f"Error exportando a Excel: {e}")

        messagebox.showinfo("Exportación Exitosa", f"Datos respaldados correctamente en:\n• {self.json_file}")

if __name__ == "__main__":
    app = App()
    app.mainloop()