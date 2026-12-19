☕ Cafetería Express — Sistema de Gestión Avanzada de Pedidos (v2.0)

Aplicación de escritorio desarrollada en Python con interfaz gráfica moderna (CustomTkinter y Tkinter/ttk) diseñada para administrar de forma integral los pedidos, el historial de clientes, las métricas clave de negocio (KPIs) y la exportación de reportes de una cafetería o negocio de distribución de café.

✨ Funcionalidades Principales

• 📊 Panel de KPIs en Tiempo Real: Cálculo automático de la recaudación total (€) y detección dinámica del producto estrella más vendido a partir de todo el historial registrado.

• 🛒 Selector Modular de Productos: Ventana modal independiente (SelectorProductosModal en modales.py) conectada a un catálogo de precios predefinido con cálculo automático de importes.

• 🚦 Clasificación de Fidelidad de Clientes (Semáforo): Categorización automática según la recurrencia de compra:
	
	• 🟢 Cliente Frecuente (VIP): 5 o más pedidos registrados.
	
	• 🟡 Cliente Regular: Entre 2 y 4 pedidos.
	
	• 🔴 Cliente Nuevo / Esporádico: 1 pedido.

• ⏱️ Validación Lógica y Control de Entregas: Comprobación automática de integridad de fechas (evita registrar entregas anteriores a la fecha de pedido) y cálculo de días de demora.

• 🔍 Buscador Instantáneo: Filtrado dinámico en tiempo real por nombre de cliente directamente sobre la tabla principal (ttk.Treeview).

• 🗂️ Gestión Detallada por Cliente: Vista dedicada para consultar el historial individual de transacciones, eliminar el último pedido, dar de baja a un cliente completo y generar tickets/comprobantes en formato .txt.

• 📈 Exportación Multi-formato: Persistencia local estructurada en JSON (pedidos_cafeteria.json) con codificación UTF-8 y exportación tabular a Excel (.xlsx) mediante pandas.

• 🌓 Modo Oscuro y Modo Claro: Selector visual integrado en la barra lateral que adapta dinámicamente tanto los widgets de CustomTkinter como los estilos personalizados de las tablas ttk.Treeview.

🛠️ Tecnologías y Arquitectura

• Lenguaje: Python 3.x

• Interfaz Gráfica: customtkinter, tkinter (ttk.Treeview, messagebox)

• Selector de Fechas: tkcalendar (DateEntry) con fallback automático a campos de entrada validados (DD/MM/YYYY) si la librería no está instalada.

• Exportación de Datos: pandas + openpyxl (con respaldo seguro en JSON).

• Módulos Estándar: json, os, datetime.

Estructura del Proyecto

• main.py — Punto de entrada, lógica principal de negocio e interfaz (Clase App).

• modales.py — Componente modal desacoplado para selección múltiple de productos.

• requirements.txt — Dependencias del proyecto.

• README.md — Documentación técnica.

• LICENSE — Licencia MIT.

🚀 Instalación y Ejecución

1. Clona este repositorio:
git clone https://github.com/Sebastian-creator78/Mi_proyecto_Cafeteria.git
cd Mi_proyecto_Cafeteria
2. Crea y activa un entorno virtual (recomendado):
python -m venv venv
En Windows: venv\Scripts\activate
En Linux / macOS: source venv/bin/activate
3. Instala las dependencias:
pip install -r requirements.txt
4. Ejecuta la aplicación:
python main.py

👨‍💻 Autor

Sebastián Sánchez
Desarrollador de Software | GitHub

📄 Licencia

Este proyecto está bajo la Licencia MIT. Consulta el archivo LICENSE para más detalles.
