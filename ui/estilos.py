"""
Estilos y configuración visual para la Cafetería Express.
"""

from typing import Dict, Tuple


# ===== CONFIGURACIÓN DE APARIENCIA =====

APPEARANCE_MODE = "Dark"
COLOR_THEME = "green"

# Tamaño de ventana principal
WINDOW_WIDTH = 1180
WINDOW_HEIGHT = 820
WINDOW_MIN_WIDTH = 1050
WINDOW_MIN_HEIGHT = 750

# Ancho de barra lateral
SIDEBAR_WIDTH = 220

# ===== PALETA DE COLORES =====

COLORES = {
    # Verdes (primarios)
    "verde_principal": "#2E7D32",
    "verde_oscuro": "#1B5E20",
    "verde_claro": "#4CAF50",
    
    # Azules
    "azul_principal": "#0288D1",
    "azul_oscuro": "#01579B",
    
    # Naranjas (acentos)
    "naranja_principal": "#FF9800",
    "naranja_oscuro": "#D35400",
    
    # Grises
    "gris_sidebar": "#37474F",
    "gris_oscuro": "#263238",
    "gris_claro": "#B0BEC5",
    "gris_medio": "#666666",
    
    # Rojos (acciones destructivas)
    "rojo_principal": "#C0392B",
    "rojo_oscuro": "#962D22",
    
    # Grises para botones neutros
    "gris_neutro": "#7F8C8D",
    "gris_neutro_oscuro": "#626567",
    
    # Estados
    "estado_frecuente": "#4CAF50",  # Verde
    "estado_regular": "#D4AC0D",     # Amarillo
    "estado_nuevo": "#C0392B",       # Rojo
}

# ===== COLORES POR MODO =====

COLORES_MODO = {
    "light": {
        "fondo_panel": "#f0f0f0",
        "fondo_tabla": "#ffffff",
        "texto_tabla": "#000000",
        "encabezado_bg": "#e0e0e0",
        "encabezado_fg": "#000000",
        "fondo_sidebar": "#e0e0e0",
    },
    "dark": {
        "fondo_panel": "#1e1e1e",
        "fondo_tabla": "#2a2a2a",
        "texto_tabla": "#ffffff",
        "encabezado_bg": "#333333",
        "encabezado_fg": "#ffffff",
        "fondo_sidebar": "#121212",
    }
}

# ===== FUENTES =====

FUENTES = {
    "titulo_grande": ("Segoe UI", 20, "bold"),
    "titulo_medio": ("Segoe UI", 16, "bold"),
    "titulo_pequeno": ("Segoe UI", 13, "bold"),
    "boton": ("Segoe UI", 12, "bold"),
    "boton_pequeno": ("Segoe UI", 11, "bold"),
    "etiqueta": ("Segoe UI", 11),
    "etiqueta_pequeña": ("Segoe UI", 10),
    "normal": ("Segoe UI", 11),
}

# ===== DIMENSIONES =====

DIMENSIONES = {
    "altura_entrada": 38,
    "altura_boton": 38,
    "altura_boton_pequeño": 35,
    "altura_boton_tabla": 42,
    "padding_grande": 20,
    "padding_medio": 15,
    "padding_pequeño": 10,
    "padding_minimo": 5,
    "radio_esquina": 10,
}


def obtener_color(nombre: str, por_defecto: str = "#FFFFFF") -> str:
    """
    Obtiene un color de la paleta.
    
    Args:
        nombre: Nombre del color
        por_defecto: Color por defecto si no se encuentra
        
    Returns:
        str: Código hexadecimal del color
    """
    return COLORES.get(nombre, por_defecto)


def obtener_fuente(nombre: str) -> Tuple:
    """
    Obtiene una fuente predefinida.
    
    Args:
        nombre: Nombre de la fuente
        
    Returns:
        tuple: Tupla (familia, tamaño, estilo)
    """
    return FUENTES.get(nombre, FUENTES["normal"])


def obtener_dimension(nombre: str, por_defecto: int = 0) -> int:
    """
    Obtiene una dimensión predefinida.
    
    Args:
        nombre: Nombre de la dimensión
        por_defecto: Valor por defecto si no se encuentra
        
    Returns:
        int: Valor de la dimensión
    """
    return DIMENSIONES.get(nombre, por_defecto)


def obtener_colores_modo(modo: str) -> Dict[str, str]:
    """
    Obtiene los colores para un modo específico.
    
    Args:
        modo: "light" o "dark"
        
    Returns:
        dict: Diccionario de colores para el modo
    """
    return COLORES_MODO.get(modo, COLORES_MODO["dark"])
