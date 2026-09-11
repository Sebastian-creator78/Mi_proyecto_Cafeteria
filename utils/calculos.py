"""
Utilidades de cálculo para KPIs y estadísticas de la Cafetería Express.
"""

from datetime import datetime
from typing import Dict, Tuple


def calcular_demora_dias(fecha_pedido_str: str, fecha_entrega_str: str) -> str:
    """
    Calcula los días de demora entre dos fechas.
    
    Args:
        fecha_pedido_str: Fecha de pedido en formato DD/MM/YYYY
        fecha_entrega_str: Fecha de entrega en formato DD/MM/YYYY
        
    Returns:
        str: Descripción de la demora (ej: "5 días", "0 días")
    """
    try:
        d1 = datetime.strptime(fecha_pedido_str.strip(), "%d/%m/%Y")
        d2 = datetime.strptime(fecha_entrega_str.strip(), "%d/%m/%Y")
        diff = (d2 - d1).days
        
        if diff < 0:
            return "0 días"
        return f"{diff} día{'s' if diff != 1 else ''}"
    except (ValueError, AttributeError):
        return "Sin datos"


def calcular_frecuencia_cliente(num_pedidos: int) -> Tuple[str, str]:
    """
    Clasifica al cliente según su frecuencia de compra.
    
    Args:
        num_pedidos: Cantidad de pedidos del cliente
        
    Returns:
        tuple: (texto_frecuencia, color_hex)
    """
    if num_pedidos >= 5:
        return "🟢 Cliente Frecuente (VIP)", "#4CAF50"
    elif 2 <= num_pedidos <= 4:
        return "🟡 Cliente Regular", "#D4AC0D"
    else:
        return "🔴 Cliente Nuevo / Esporádico", "#C0392B"


def calcular_kpis(datos: Dict) -> Tuple[float, str]:
    """
    Calcula los KPIs principales: recaudación total y producto estrella.
    
    Args:
        datos: Diccionario con todos los clientes y sus pedidos
        
    Returns:
        tuple: (total_recaudado, producto_estrella)
    """
    total_recaudado = 0.0
    conteo_productos = {}

    for cliente, info in datos.items():
        historial = info.get("historial", [])
        if not isinstance(historial, list):
            continue

        for pedido in historial:
            if not isinstance(pedido, dict):
                continue

            total_recaudado += float(pedido.get("total", 0.0))

            productos_pedido = pedido.get("productos", [])
            if isinstance(productos_pedido, list):
                for prod in productos_pedido:
                    if isinstance(prod, dict):
                        nombre = prod.get("producto", "Desconocido")
                        cantidad_str = prod.get("cantidad", "1")
                        try:
                            cantidad_int = int(cantidad_str)
                        except (ValueError, TypeError):
                            cantidad_int = 1
                        conteo_productos[nombre] = conteo_productos.get(nombre, 0) + cantidad_int

    if conteo_productos:
        try:
            producto_estrella = max(
                conteo_productos,
                key=lambda k: conteo_productos[k]
            )
        except (ValueError, KeyError):
            producto_estrella = "Ninguno"
    else:
        producto_estrella = "Ninguno"

    return total_recaudado, producto_estrella


def obtener_total_historial_cliente(historial: list) -> float:
    """
    Calcula el total gastado por un cliente.
    
    Args:
        historial: Lista de pedidos del cliente
        
    Returns:
        float: Total gastado
    """
    return sum(
        float(pedido.get("total", 0.0)) 
        for pedido in historial 
        if isinstance(pedido, dict)
    )
