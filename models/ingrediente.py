from typing import Optional, Dict, Any

class Ingrediente:
    """
    Clase que representa un ingrediente de una receta.
    Un ingrediente es la relación entre una receta y un insumo,
    incluyendo la cantidad utilizada.
    """
    
    def __init__(self, 
                 id: Optional[int] = None,
                 receta_id: Optional[int] = None, 
                 insumo_id: Optional[int] = None, 
                 cantidad: float = 0.0,
                 nombre_insumo: str = "",
                 unidad: str = "",
                 precio_unitario: float = 0.0,
                 contenido_neto: float = 1.0):
        """
        Inicializa un nuevo ingrediente.
        
        Args:
            id: ID del ingrediente en la base de datos
            receta_id: ID de la receta a la que pertenece
            insumo_id: ID del insumo asociado
            cantidad: Cantidad del insumo utilizada
            nombre_insumo: Nombre del insumo (para facilitar la referencia)
            unidad: Unidad de medida del insumo
            precio_unitario: Precio por unidad mínima del insumo
            contenido_neto: Contenido neto del insumo
        """
        self.id = id
        self.receta_id = receta_id
        self.insumo_id = insumo_id
        self.cantidad = cantidad
        self.nombre_insumo = nombre_insumo
        self.unidad = unidad
        self.precio_unitario = precio_unitario
        self.contenido_neto = contenido_neto
    
    @property
    def costo(self) -> float:
        """
        Calcula el costo del ingrediente basado en la cantidad y el precio unitario.
        
        Returns:
            Costo total del ingrediente
        """
        # Si el contenido_neto es relevante, ajustamos el cálculo
        if self.contenido_neto > 0:
            return self.cantidad * (self.precio_unitario / self.contenido_neto)
        return self.cantidad * self.precio_unitario
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Ingrediente':
        """
        Crea un objeto Ingrediente a partir de un diccionario.
        
        Args:
            data: Diccionario con los datos del ingrediente
            
        Returns:
            Nuevo objeto Ingrediente
        """
        return cls(
            id=data.get('id'),
            receta_id=data.get('receta_id'),
            insumo_id=data.get('insumo_id'),
            cantidad=data.get('cantidad', 0.0),
            nombre_insumo=data.get('nombre', ''),
            unidad=data.get('unidad', ''),
            precio_unitario=data.get('precio_unitario', 0.0),
            contenido_neto=data.get('contenido_neto', 1.0)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el ingrediente a un diccionario.
        
        Returns:
            Datos del ingrediente en forma de diccionario
        """
        return {
            'id': self.id,
            'receta_id': self.receta_id,
            'insumo_id': self.insumo_id,
            'cantidad': self.cantidad,
            'nombre': self.nombre_insumo,
            'unidad': self.unidad,
            'precio_unitario': self.precio_unitario,
            'contenido_neto': self.contenido_neto,
            'costo': self.costo
        }
    
    def __str__(self) -> str:
        """Representación de cadena del ingrediente."""
        return f"{self.nombre_insumo} - {self.cantidad} {self.unidad}"
    
    def __repr__(self) -> str:
        """Representación para debugging."""
        return f"Ingrediente(id={self.id}, nombre='{self.nombre_insumo}', cantidad={self.cantidad})"