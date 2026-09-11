"""
Utilidades de validación para la aplicación Cafetería Express.
"""

from datetime import datetime
from typing import Tuple


def validar_nombre_cliente(nombre: str) -> Tuple[bool, str]:
    """
    Valida el nombre del cliente.
    
    Args:
        nombre: Nombre del cliente a validar
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    nombre = nombre.strip()
    if not nombre:
        return False, "El nombre del cliente es requerido"
    if len(nombre) < 2:
        return False, "El nombre debe tener al menos 2 caracteres"
    if len(nombre) > 50:
        return False, "El nombre no puede exceder 50 caracteres"
    return True, ""


def validar_total(total_str: str) -> Tuple[bool, float, str]:
    """
    Valida el total del pedido.
    
    Args:
        total_str: String del total a validar
        
    Returns:
        tuple: (es_valido, valor_total, mensaje_error)
    """
    total_str = total_str.strip()
    if not total_str:
        return False, 0.0, "El total es requerido"
    
    try:
        total = float(total_str)
        if total <= 0:
            return False, 0.0, "El total debe ser mayor a 0"
        return True, total, ""
    except ValueError:
        return False, 0.0, "El total debe ser un número válido"


def validar_fecha(fecha_str: str, nombre_campo: str = "fecha") -> Tuple[bool, str]:
    """
    Valida el formato de fecha DD/MM/YYYY.
    
    Args:
        fecha_str: String de fecha a validar
        nombre_campo: Nombre del campo para el mensaje de error
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    fecha_str = fecha_str.strip()
    if not fecha_str:
        return False, f"La {nombre_campo} es requerida"
    
    try:
        datetime.strptime(fecha_str, "%d/%m/%Y")
        return True, ""
    except ValueError:
        return False, f"Formato de {nombre_campo} inválido (usar DD/MM/YYYY)"


def validar_fechas_consistentes(
    fecha_pedido: str, 
    fecha_entrega: str
) -> Tuple[bool, str]:
    """
    Valida que la fecha de entrega sea posterior a la de pedido.
    
    Args:
        fecha_pedido: Fecha de pedido en formato DD/MM/YYYY
        fecha_entrega: Fecha de entrega en formato DD/MM/YYYY
        
    Returns:
        tuple: (es_valido, mensaje_error)
    """
    try:
        d_p = datetime.strptime(fecha_pedido.strip(), "%d/%m/%Y")
        d_e = datetime.strptime(fecha_entrega.strip(), "%d/%m/%Y")
        
        if d_e < d_p:
            return False, "La fecha de entrega no puede ser anterior a la fecha del pedido"
        return True, ""
    except ValueError:
        return False, "Error al procesar las fechas"


def validar_cantidad(cantidad_str: str) -> Tuple[bool, int, str]:
    """
    Valida la cantidad de un producto.
    
    Args:
        cantidad_str: String de cantidad a validar
        
    Returns:
        tuple: (es_valido, cantidad, mensaje_error)
    """
    cantidad_str = cantidad_str.strip()
    if not cantidad_str:
        return False, 0, "La cantidad es requerida"
    
    try:
        cantidad = int(cantidad_str)
        if cantidad <= 0:
            return False, 0, "La cantidad debe ser mayor a 0"
        return True, cantidad, ""
    except ValueError:
        return False, 0, "La cantidad debe ser un número entero válido"
