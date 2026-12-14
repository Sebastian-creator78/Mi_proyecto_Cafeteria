# ☕ Sistema de Gestión de Cafetería

Aplicación de escritorio desarrollada en **Python** utilizando **CustomTkinter** y **Tkinter** estándar para administrar de forma integral los pedidos, clientes y reportes de ventas de una cafetería.

## 🚀 Funcionalidades principales
* **Interfaz gráfica moderna:** Ventanas interactivas y modales desarrollados con CustomTkinter (`main.py` y `modales.py`).
* **Gestión de pedidos:** Registro, consulta y administración completa de órdenes (`GestionPedidos.py`).
* **Persistencia de datos:** Almacenamiento estructurado de los pedidos en formato JSON (`pedidos_cafeteria.json`).
* **Generación de tickets:** Emisión automática de comprobantes de compra en formato de texto (`.txt`).
* **Reportes de ventas:** Exportación del historial de pedidos a hojas de cálculo Excel (`.xlsx`).

## 📂 Estructura del proyecto
* `main.py` — Punto de entrada e interfaz principal de la aplicación.
* `GestionPedidos.py` — Lógica central para el manejo y cálculo de órdenes.
* `modales.py` — Ventanas emergentes y diálogos de interacción.
* `pedidos_cafeteria.json` — Base de datos local de pedidos.
* `Documentación del Proyecto Sebastian Sanchez.docx` — Documentación técnica del proyecto.

## 🛠️ Cómo ejecutarlo
1. Clona o descarga este repositorio.
2. Instala las dependencias necesarias (`customtkinter`, `openpyxl` o `pandas`).
3. Ejecuta el programa principal:
   ```bash
   python main.py
   ```
