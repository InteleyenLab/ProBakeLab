from typing import Optional, List, Dict, Any
from models.ingrediente import Ingrediente

class Receta:
    """
    Clase que representa una receta de postre.
    Contiene la información básica de la receta y métodos para cálculos relacionados.
    """
    
    def __init__(self, 
                 id: Optional[int] = None,
                 nombre: str = "",
                 porciones: int = 4,
                 categoria: str = "",
                 tiempo_preparacion: int = 30,
                 tiempo_coccion: int = 45,
                 dificultad: str = "Intermedio",
                 margen_sugerido: float = 80.0,
                 ingredientes: Optional[List[Ingrediente]] = None):
        """
        Inicializa una nueva receta.
        
        Args:
            id: ID de la receta en la base de datos
            nombre: Nombre de la receta
            porciones: Número de porciones que produce la receta
            categoria: Categoría del postre (ej: "Pastel", "Galleta")
            tiempo_preparacion: Tiempo de preparación en minutos
            tiempo_coccion: Tiempo de cocción en minutos
            dificultad: Nivel de dificultad ("Fácil", "Intermedio", "Difícil", "Profesional")
            margen_sugerido: Porcentaje de margen sugerido
            ingredientes: Lista de ingredientes
        """
        self.id = id
        self.nombre = nombre
        self.porciones = porciones
        self.categoria = categoria
        self.tiempo_preparacion = tiempo_preparacion
        self.tiempo_coccion = tiempo_coccion
        self.dificultad = dificultad
        self.margen_sugerido = margen_sugerido
        self.ingredientes = ingredientes or []
    
    #############################################################
    # PROPIEDADES Y MÉTODOS DE CÁLCULO
    #############################################################
    
    @property
    def tiempo_total(self) -> int:
        """Calcula el tiempo total necesario para la receta en minutos."""
        return self.tiempo_preparacion + self.tiempo_coccion
    
    def calcular_costo_total(self) -> float:
        """Calcula el costo total de la receta sumando el costo de los ingredientes."""
        return sum(ingrediente.costo for ingrediente in self.ingredientes)
    
    def calcular_costo_porcion(self) -> float:
        """Calcula el costo por porción."""
        if not self.porciones or self.porciones <= 0:
            return 0.0
        return self.calcular_costo_total() / self.porciones
    
    def calcular_precio_venta(self, margen: Optional[float] = None) -> float:
        """
        Calcula el precio de venta sugerido basado en el costo y el margen.
        
        Args:
            margen: Margen de utilidad (%) - Si no se proporciona, usa el de la receta
                
        Returns:
            float: Precio de venta sugerido
        """
        if margen is None:
            margen = self.margen_sugerido
        
        # Convertir el margen a factor decimal
        factor_margen = margen / 100
        costo_porcion = self.calcular_costo_porcion()
        
        # Si el margen es >= 100%, tratarlo como markup
        if factor_margen >= 1:
            return costo_porcion * (1 + factor_margen)
        
        # Fórmula estándar: Precio = Costo / (1 - Margen)
        return costo_porcion / (1 - factor_margen) if factor_margen < 1 else 0
    
    #############################################################
    # GESTIÓN DE INGREDIENTES
    #############################################################
    
    def agregar_ingrediente(self, ingrediente: Ingrediente) -> None:
        """
        Agrega un ingrediente a la receta.
        
        Args:
            ingrediente: El ingrediente a agregar
        """
        # Establecer receta_id si la receta tiene ID
        if self.id is not None:
            ingrediente.receta_id = self.id
        
        self.ingredientes.append(ingrediente)
    
    def eliminar_ingrediente(self, ingrediente_id: int) -> bool:
        """
        Elimina un ingrediente de la receta por su ID.
        
        Args:
            ingrediente_id: ID del ingrediente a eliminar
            
        Returns:
            bool: True si fue eliminado, False si no se encontró
        """
        for i, ingrediente in enumerate(self.ingredientes):
            if ingrediente.id == ingrediente_id:
                self.ingredientes.pop(i)
                return True
        return False
    
    #############################################################
    # CONVERSIÓN DE FORMATOS
    #############################################################
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Receta':
        """
        Crea un objeto Receta a partir de un diccionario.
        
        Args:
            data: Diccionario con los datos de la receta
            
        Returns:
            Receta: Nuevo objeto Receta
        """
        # Manejar ingredientes de manera segura
        ingredientes_data = data.get('ingredientes', [])
        if 'ingredientes' in data:
            data_copy = data.copy()
            data_copy.pop('ingredientes')
        else:
            data_copy = data
            
        ingredientes = [Ingrediente.from_dict(ing_data) for ing_data in ingredientes_data]
        
        # Crear la receta con el resto de los datos
        return cls(
            id=data_copy.get('id'),
            nombre=data_copy.get('nombre', ''),
            porciones=data_copy.get('porciones', 4),
            categoria=data_copy.get('categoria', ''),
            tiempo_preparacion=data_copy.get('tiempo_preparacion', 30),
            tiempo_coccion=data_copy.get('tiempo_coccion', 45),
            dificultad=data_copy.get('dificultad', 'Intermedio'),
            margen_sugerido=data_copy.get('margen_sugerido', 80.0),
            ingredientes=ingredientes
        )
    
    def to_dict(self, include_ingredientes: bool = True) -> Dict[str, Any]:
        """
        Convierte la receta a un diccionario.
        
        Args:
            include_ingredientes: Si se deben incluir los ingredientes
            
        Returns:
            dict: Datos de la receta en forma de diccionario
        """
        result = {
            'id': self.id,
            'nombre': self.nombre,
            'porciones': self.porciones,
            'categoria': self.categoria,
            'tiempo_preparacion': self.tiempo_preparacion,
            'tiempo_coccion': self.tiempo_coccion,
            'dificultad': self.dificultad,
            'margen_sugerido': self.margen_sugerido,
            'tiempo_total': self.tiempo_total,
            'costo_total': self.calcular_costo_total(),
            'costo_porcion': self.calcular_costo_porcion()
        }
        
        if include_ingredientes:
            result['ingredientes'] = [ing.to_dict() for ing in self.ingredientes]
        
        return result
    
    #############################################################
    # MÉTODOS ESPECIALES
    #############################################################
    
    def __str__(self) -> str:
        """Representación legible de la receta."""
        return f"{self.nombre} - {self.categoria} - {self.porciones} porciones - {self.tiempo_total} min"
    
    def __repr__(self) -> str:
        """Representación para debugging de la receta."""
        return f"Receta(id={self.id}, nombre='{self.nombre}', ingredientes={len(self.ingredientes)})"