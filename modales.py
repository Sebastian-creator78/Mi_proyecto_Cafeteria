# modales.py
import customtkinter as ctk
from tkinter import messagebox

class SelectorProductosModal(ctk.CTkToplevel):
    """Ventana flotante para seleccionar múltiples productos, sus cantidades y calcular el precio en tiempo real."""
    def __init__(self, parent, productos_catalogo, precios_catalogo, callback_guardar):
        super().__init__(parent)
        self.title("Selección Múltiple y Cálculo de Precios")

        self.geometry("620x650")
        self.minsize(600, 620)

        self.transient(parent)
        self.grab_set()

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.productos_catalogo = productos_catalogo
        self.precios_catalogo = precios_catalogo
        self.callback_guardar = callback_guardar
        self.vars_productos = {}

        ctk.CTkLabel(
            self,
            text="Seleccione productos y revise el cálculo:",
            font=("Segoe UI", 16, "bold")
        ).grid(row=0, column=0, pady=(20, 10), padx=20, sticky="w")

        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            width=580,
            height=450
        )
        self.scroll_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        for prod in productos_catalogo:
            row_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            row_frame.grid(sticky="ew", pady=6)
            row_frame.grid_columnconfigure(0, weight=1)

            var_check = ctk.BooleanVar(value=False)
            chk = ctk.CTkCheckBox(
                row_frame,
                text=prod,
                variable=var_check,
                font=("Segoe UI", 12),
                command=self.recalcular_total
            )
            chk.grid(row=0, column=0, sticky="w", padx=5)

            precio_unitario = self.precios_catalogo.get(prod, 0.0)
            lbl_precio = ctk.CTkLabel(
                row_frame,
                text=f"({precio_unitario:.2f}€)",
                font=("Segoe UI", 11),
                text_color="#888888"
            )
            lbl_precio.grid(row=0, column=1, padx=10)

            entry_cant = ctk.CTkEntry(row_frame, width=60, height=30, placeholder_text="Cant")
            entry_cant.insert(0, "1")
            entry_cant.grid(row=0, column=2, padx=10)
            entry_cant.bind("<KeyRelease>", lambda event: self.recalcular_total())

            self.vars_productos[prod] = (var_check, entry_cant, precio_unitario)

        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.grid(row=2, column=0, padx=20, pady=15, sticky="ew")
        bottom_frame.grid_columnconfigure(0, weight=1)
        bottom_frame.grid_columnconfigure(1, weight=0)

        self.lbl_total_calculado = ctk.CTkLabel(
            bottom_frame,
            text="Total Estimado: 0.00 €",
            font=("Segoe UI", 16, "bold"),
            text_color="#2E7D32"
        )
        self.lbl_total_calculado.grid(row=0, column=0, sticky="w")

        self.btn_aceptar = ctk.CTkButton(
            bottom_frame,
            text="✅ Confirmar",
            command=self.confirmar,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            height=42,
            font=("Segoe UI", 13, "bold"),
            width=160
        )
        self.btn_aceptar.grid(row=0, column=1, padx=10)

    def recalcular_total(self):
        total_acumulado = 0.0
        for prod, (var, entry, precio_unit) in self.vars_productos.items():
            if var.get():
                cant_str = entry.get().strip()
                if cant_str.isdigit() and int(cant_str) > 0:
                    total_acumulado += precio_unit * int(cant_str)
        self.lbl_total_calculado.configure(text=f"Total Estimado: {total_acumulado:.2f} €")

    def confirmar(self):
        seleccionados = []
        total_final = 0.0

        for prod, (var, entry, precio_unit) in self.vars_productos.items():
            if var.get():
                cant = entry.get().strip() or "1"
                if not cant.isdigit() or int(cant) <= 0:
                    messagebox.showwarning(
                        "Aviso",
                        f"La cantidad para '{prod}' debe ser un número válido.",
                        parent=self
                    )
                    return

                cantidad_int = int(cant)
                seleccionados.append({"producto": prod, "cantidad": str(cantidad_int)})
                total_final += precio_unit * cantidad_int

        if not seleccionados:
            messagebox.showwarning("Aviso", "Debes seleccionar al menos un producto.", parent=self)
            return

        self.callback_guardar(seleccionados, total_final)
        self.destroy()
