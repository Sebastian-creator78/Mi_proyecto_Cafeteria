"""
Modelos de datos para la aplicación Cafetería Express.
Contiene las estructuras de datos principales.
"""

from dataclasses import dataclass, field
from typing import List, Dict
from datetime import datetime


@dataclass
class Producto:
    """Representa un producto en un pedido."""
    nombre: str
    cantidad: int
    precio_unitario: float

    def obtener_subtotal(self) -> float:
        """Calcula el subtotal del producto."""
        return self.cantidad * self.precio_unitario

    def validar(self) -> bool:
        """Valida que los datos sean correctos."""
        return self.cantidad > 0 and self.precio_unitario > 0


@dataclass
class Pedido:
    """Representa un pedido completo."""
    productos: List[Dict] = field(default_factory=list)
    fecha_pedido: str = ""
    fecha_entrega: str = ""
    total: float = 0.0

    def obtener_total(self) -> float:
        """Calcula el total del pedido."""
        return sum(
            int(p.get("cantidad", 0)) * p.get("precio_unitario", 0)
            for p in self.productos
        )

    def validar(self) -> tuple[bool, str]:
        """
        Valida el pedido.
        
        Returns:
            tuple: (es_valido, mensaje_error)
        """
        if not self.productos:
            return False, "El pedido debe tener al menos un producto"
        
        if not self.fecha_pedido or not self.fecha_entrega:
            return False, "Las fechas del pedido son requeridas"
        
        try:
            fecha_p = datetime.strptime(self.fecha_pedido, "%d/%m/%Y")
            fecha_e = datetime.strptime(self.fecha_entrega, "%d/%m/%Y")
            
            if fecha_e < fecha_p:
                return False, "La fecha de entrega no puede ser anterior al pedido"
        except ValueError:
            return False, "Formato de fecha inválido (usar DD/MM/YYYY)"
        
        if self.total <= 0:
            return False, "El total debe ser mayor a 0"
        
        return True, ""


@dataclass
class Cliente:
    """Representa un cliente con su historial."""
    nombre: str
    historial: List[Pedido] = field(default_factory=list)

    def agregar_pedido(self, pedido: Pedido) -> None:
        """Agrega un pedido al historial."""
        self.historial.append(pedido)

    def obtener_total_gastado(self) -> float:
        """Calcula el total gastado por el cliente."""
        return sum(pedido.total for pedido in self.historial)

    def obtener_num_pedidos(self) -> int:
        """Retorna la cantidad de pedidos."""
        return len(self.historial)

    def obtener_ultimo_pedido(self) -> Pedido | None:
        """Retorna el último pedido o None."""
        return self.historial[-1] if self.historial else None

    def eliminar_ultimo_pedido(self) -> bool:
        """Elimina el último pedido. Retorna True si tuvo éxito."""
        if self.historial:
            self.historial.pop()
            return True
        return False
