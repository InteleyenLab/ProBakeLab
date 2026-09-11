from typing import Optional, Dict, Any
from datetime import datetime

class Insumo:
    """
    Clase que representa un insumo (ingrediente base) utilizado en las recetas.
    """
    
    def __init__(self, 
                 id: Optional[int] = None,
                 nombre: str = "",
                 contenido_neto: float = 1.0,
                 unidad: str = "",
                 precio: float = 0.0,
                 fecha_actualizacion: Optional[str] = None):
        """
        Inicializa un nuevo insumo.
        
        Args:
            id: ID del insumo en la base de datos
            nombre: Nombre del insumo
            contenido_neto: Cantidad total del insumo en su presentación
            unidad: Unidad de medida del insumo (Gr, Kg, Lt, etc)
            precio: Precio total del insumo en su presentación
            fecha_actualizacion: Fecha de la última actualización de precio
        """
        self.id = id
        self.nombre = nombre
        self.contenido_neto = contenido_neto
        self.unidad = unidad
        self.precio = precio
        self.fecha_actualizacion = fecha_actualizacion or datetime.now().strftime("%Y-%m-%d")
    
    @property
    def precio_unitario(self) -> float:
        """
        Calcula el precio por unidad mínima del insumo.
        
        Returns:
            Precio por unidad (precio total / contenido neto)
        """
        if self.contenido_neto <= 0:
            return 0.0
        return self.precio / self.contenido_neto
    
    def actualizar_precio(self, nuevo_precio: float) -> None:
        """
        Actualiza el precio del insumo y la fecha de actualización.
        
        Args:
            nuevo_precio: Nuevo precio del insumo
        """
        self.precio = nuevo_precio
        self.fecha_actualizacion = datetime.now().strftime("%Y-%m-%d")
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Insumo':
        """
        Crea un objeto Insumo a partir de un diccionario.
        
        Args:
            data: Diccionario con los datos del insumo
            
        Returns:
            Nuevo objeto Insumo
        """
        return cls(
            id=data.get('id'),
            nombre=data.get('nombre', ''),
            contenido_neto=data.get('contenido_neto', 1.0),
            unidad=data.get('unidad', ''),
            precio=data.get('precio', 0.0),
            fecha_actualizacion=data.get('fecha_actualizacion')
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el insumo a un diccionario.
        
        Returns:
            Datos del insumo en forma de diccionario
        """
        return {
            'id': self.id,
            'nombre': self.nombre,
            'contenido_neto': self.contenido_neto,
            'unidad': self.unidad,
            'precio': self.precio,
            'fecha_actualizacion': self.fecha_actualizacion,
            'precio_unitario': self.precio_unitario
        }
    
    def __str__(self) -> str:
        """Representación de cadena del insumo."""
        return f"{self.nombre} - {self.contenido_neto} {self.unidad} - ${self.precio:.2f}"
    
    def __repr__(self) -> str:
        """Representación para debugging."""
        return f"Insumo(id={self.id}, nombre='{self.nombre}', precio={self.precio})"