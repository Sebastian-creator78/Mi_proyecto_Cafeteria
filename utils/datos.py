"""
Utilidades para manejo de datos JSON de la Cafetería Express.
"""

import os
import json
from typing import Dict, Optional


class GestorDatos:
    """Gestiona la persistencia de datos en JSON."""
    
    def __init__(self, nombre_archivo: str = "pedidos_cafeteria.json"):
        """
        Inicializa el gestor de datos.
        
        Args:
            nombre_archivo: Nombre del archivo JSON a usar
        """
        self.nombre_archivo = nombre_archivo
        self.datos = self._cargar_datos()
    
    def _cargar_datos(self) -> Dict:
        """
        Carga los datos desde el archivo JSON.
        
        Returns:
            dict: Datos cargados o diccionario vacío
        """
        if os.path.exists(self.nombre_archivo):
            try:
                with open(self.nombre_archivo, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def guardar_datos(self) -> bool:
        """
        Guarda los datos actuales al archivo JSON.
        
        Returns:
            bool: True si se guardó exitosamente, False si hubo error
        """
        try:
            with open(self.nombre_archivo, "w", encoding="utf-8") as f:
                json.dump(self.datos, f, ensure_ascii=False, indent=4)
            return True
        except IOError:
            return False
    
    def obtener_datos(self) -> Dict:
        """
        Obtiene todos los datos.
        
        Returns:
            dict: Todos los datos almacenados
        """
        return self.datos
    
    def establecer_datos(self, datos: Dict) -> None:
        """
        Establece los datos completos.
        
        Args:
            datos: Diccionario con los nuevos datos
        """
        self.datos = datos
    
    def obtener_cliente(self, nombre_cliente: str) -> Optional[Dict]:
        """
        Obtiene la información de un cliente específico.
        
        Args:
            nombre_cliente: Nombre del cliente
            
        Returns:
            dict or None: Datos del cliente o None si no existe
        """
        return self.datos.get(nombre_cliente)
    
    def agregar_cliente(self, nombre_cliente: str) -> None:
        """
        Agrega un nuevo cliente.
        
        Args:
            nombre_cliente: Nombre del cliente
        """
        if nombre_cliente not in self.datos:
            self.datos[nombre_cliente] = {"historial": []}
    
    def agregar_pedido(self, nombre_cliente: str, pedido: Dict) -> None:
        """
        Agrega un pedido al historial de un cliente.
        
        Args:
            nombre_cliente: Nombre del cliente
            pedido: Diccionario con los datos del pedido
        """
        if nombre_cliente not in self.datos:
            self.agregar_cliente(nombre_cliente)
        
        self.datos[nombre_cliente]["historial"].append(pedido)
    
    def eliminar_ultimo_pedido(self, nombre_cliente: str) -> bool:
        """
        Elimina el último pedido de un cliente.
        
        Args:
            nombre_cliente: Nombre del cliente
            
        Returns:
            bool: True si se eliminó, False si no había pedidos
        """
        if nombre_cliente not in self.datos:
            return False
        
        historial = self.datos[nombre_cliente].get("historial", [])
        if historial:
            historial.pop()
            if not historial:
                del self.datos[nombre_cliente]
            return True
        return False
    
    def eliminar_cliente(self, nombre_cliente: str) -> bool:
        """
        Elimina completamente un cliente y su historial.
        
        Args:
            nombre_cliente: Nombre del cliente
            
        Returns:
            bool: True si se eliminó, False si no existía
        """
        if nombre_cliente in self.datos:
            del self.datos[nombre_cliente]
            return True
        return False
    
    def obtener_lista_clientes(self) -> list:
        """
        Obtiene la lista de nombres de todos los clientes.
        
        Returns:
            list: Lista de nombres de clientes
        """
        return list(self.datos.keys())
