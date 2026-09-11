"""
Módulo de repositorios para acceso a datos.
Implementa clases para gestionar insumos, recetas e ingredientes en la base de datos.
"""

import sqlite3
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple, Union

from data.database import DatabaseManager
from models.insumo import Insumo
from models.receta import Receta
from models.ingrediente import Ingrediente

logger = logging.getLogger('repository')

#############################################################
# REPOSITORIO DE INSUMOS
#############################################################

class InsumoRepository:
    """
    Repositorio para gestionar insumos en la base de datos.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Inicializa el repositorio con una conexión a la base de datos.
        
        Args:
            db_manager: Instancia de DatabaseManager para acceso a la BD
        """
        self.db_manager = db_manager
        # Asegurar que la columna rendimiento existe en la tabla insumos
        self._asegurar_columna_rendimiento()
    
    def _asegurar_columna_rendimiento(self):
        """Verifica y crea la columna rendimiento si no existe"""
        try:
            # Verificar si la columna rendimiento existe
            check_column = """
            SELECT COUNT(*) FROM pragma_table_info('insumos') 
            WHERE name='rendimiento';
            """
            count = self.db_manager.fetch_one(check_column)[0]
            
            # Si no existe, agregarla
            if count == 0:
                add_column = "ALTER TABLE insumos ADD COLUMN rendimiento REAL DEFAULT 100.0;"
                self.db_manager.execute_query(add_column)
                logger.info("Columna 'rendimiento' agregada a la tabla insumos")
        except Exception as e:
            logger.error(f"Error al verificar/crear columna rendimiento: {e}")
    
    def get_all(self) -> List[Dict[str, Any]]:
        """
        Obtiene todos los insumos de la base de datos.
        
        Returns:
            Lista de diccionarios con datos de insumos
        """
        try:
            rows = self.db_manager.fetch_all(
                """SELECT id, nombre, contenido_neto, unidad, precio, 
                        fecha_actualizacion, rendimiento FROM insumos ORDER BY nombre"""
            )
            
            return [
                {
                    'id': row[0],
                    'nombre': row[1],
                    'contenido_neto': row[2],
                    'unidad': row[3],
                    'precio': row[4],
                    'fecha_actualizacion': row[5],
                    'rendimiento': row[6] if len(row) > 6 and row[6] is not None else 100.0
                }
                for row in rows
            ]
        except Exception as e:
            logger.error(f"Error al obtener insumos: {e}")
            return []
    
    def get_by_id(self, insumo_id: int) -> Optional[Dict[str, Any]]:
        """
        Obtiene un insumo por su ID.
        
        Args:
            insumo_id: ID del insumo a buscar
            
        Returns:
            Diccionario con datos del insumo o None si no existe
        """
        try:
            row = self.db_manager.fetch_one(
                """SELECT id, nombre, contenido_neto, unidad, precio, 
                        fecha_actualizacion, rendimiento FROM insumos WHERE id = ?""",
                (insumo_id,)
            )
            
            if not row:
                return None
                
            return {
                'id': row[0],
                'nombre': row[1],
                'contenido_neto': row[2],
                'unidad': row[3],
                'precio': row[4],
                'fecha_actualizacion': row[5],
                'rendimiento': row[6] if len(row) > 6 and row[6] is not None else 100.0
            }
        except Exception as e:
            logger.error(f"Error al obtener insumo con ID {insumo_id}: {e}")
            return None
    
    def get_by_name(self, nombre: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene un insumo por su nombre.
        
        Args:
            nombre: Nombre del insumo a buscar
            
        Returns:
            Diccionario con datos del insumo o None si no existe
        """
        try:
            row = self.db_manager.fetch_one(
                """SELECT id, nombre, contenido_neto, unidad, precio, 
                        fecha_actualizacion, rendimiento FROM insumos WHERE nombre = ?""",
                (nombre,)
            )
            
            if not row:
                return None
                
            return {
                'id': row[0],
                'nombre': row[1],
                'contenido_neto': row[2],
                'unidad': row[3],
                'precio': row[4],
                'fecha_actualizacion': row[5],
                'rendimiento': row[6] if len(row) > 6 and row[6] is not None else 100.0
            }
        except Exception as e:
            logger.error(f"Error al obtener insumo con nombre '{nombre}': {e}")
            return None
    
    def create(self, insumo_data: Dict[str, Any]) -> int:
        """
        Crea un nuevo insumo en la base de datos.
        
        Args:
            insumo_data: Diccionario con datos del insumo
            
        Returns:
            ID del insumo creado o -1 si hay error
        """
        try:
            # Asegurar que el precio y contenido_neto sean números válidos
            precio = float(insumo_data.get('precio', 0))
            contenido_neto = float(insumo_data.get('contenido_neto', 1.0))
            if contenido_neto <= 0:
                contenido_neto = 1.0
            
            # Establecer rendimiento por defecto si no se proporciona
            rendimiento = float(insumo_data.get('rendimiento', 100.0))
                
            # Asegurarse de tener una fecha de actualización
            fecha_act = insumo_data.get('fecha_actualizacion', 
                                      datetime.now().strftime("%Y-%m-%d"))
            
            cursor = self.db_manager.execute_query(
                """INSERT INTO insumos (nombre, contenido_neto, unidad, precio, fecha_actualizacion, rendimiento) 
                    VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    insumo_data['nombre'],
                    contenido_neto,
                    insumo_data['unidad'],
                    precio,
                    fecha_act,
                    rendimiento
                )
            )
            
            return cursor.lastrowid
        except Exception as e:
            logger.error(f"Error al crear insumo: {e}")
            raise
    
    def update(self, insumo_id, data):
        """Actualiza un insumo existente en la base de datos"""
        try:
            fields = []
            values = []
            
            if 'nombre' in data:
                fields.append('nombre = ?')
                values.append(data['nombre'])
            
            if 'contenido_neto' in data:
                fields.append('contenido_neto = ?')
                values.append(data['contenido_neto'])
            
            if 'unidad' in data:
                fields.append('unidad = ?')
                values.append(data['unidad'])
            
            # Asegurarse de que el rendimiento se incluya en la actualización
            if 'rendimiento' in data:
                fields.append('rendimiento = ?')
                values.append(data['rendimiento'])
                print(f"Repository: actualizando rendimiento a {data['rendimiento']}%")
            
            if 'precio' in data:
                fields.append('precio = ?')
                values.append(data['precio'])
            
            # Siempre actualizar la fecha
            fields.append('fecha_actualizacion = ?')
            values.append(datetime.now().strftime("%Y-%m-%d"))
            
            # Añadir el ID al final de los valores para WHERE
            values.append(insumo_id)
            
            # Construir la consulta SQL
            sql = f"UPDATE insumos SET {', '.join(fields)} WHERE id = ?"
            print(f"SQL para actualizar: {sql}")
            print(f"Valores: {values}")
            
            # Ejecutar la actualización - AQUÍ ESTÁ EL CAMBIO
            self.db_manager.execute_query(sql, values)
            return True
            
        except Exception as e:
            print(f"Error al actualizar insumo: {e}")
            return False
    
    def delete(self, insumo_id: int) -> bool:
        """
        Elimina un insumo por su ID.
        
        Args:
            insumo_id: ID del insumo a eliminar
            
        Returns:
            True si la eliminación fue exitosa, False en caso contrario
        """
        try:
            self.db_manager.execute_query(
                "DELETE FROM insumos WHERE id = ?",
                (insumo_id,)
            )
            return True
        except Exception as e:
            logger.error(f"Error al eliminar insumo {insumo_id}: {e}")
            return False


#############################################################
# REPOSITORIO DE RECETAS
#############################################################

class RecetaRepository:
    """
    Repositorio para gestionar recetas en la base de datos.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Inicializa el repositorio con una conexión a la base de datos.
        
        Args:
            db_manager: Instancia de DatabaseManager para acceso a la BD
        """
        self.db_manager = db_manager
    
    def get_all(self) -> List[Dict[str, Any]]:
        """
        Obtiene todas las recetas de la base de datos.
        
        Returns:
            Lista de diccionarios con datos de recetas
        """
        try:
            rows = self.db_manager.fetch_all(
                """SELECT id, nombre, porciones, categoria, tiempo_preparacion,
                        tiempo_coccion, dificultad, margen_sugerido
                        FROM recetas ORDER BY nombre"""
            )
            
            return [
                {
                    'id': row[0],
                    'nombre': row[1],
                    'porciones': row[2],
                    'categoria': row[3],
                    'tiempo_preparacion': row[4],
                    'tiempo_coccion': row[5],
                    'dificultad': row[6],
                    'margen_sugerido': row[7]
                }
                for row in rows
            ]
        except Exception as e:
            logger.error(f"Error al obtener recetas: {e}")
            return []
    
    def get_by_id(self, receta_id: int) -> Optional[Dict[str, Any]]:
        """
        Obtiene una receta por su ID.
        
        Args:
            receta_id: ID de la receta a buscar
            
        Returns:
            Diccionario con datos de la receta o None si no existe
        """
        try:
            row = self.db_manager.fetch_one(
                """SELECT id, nombre, porciones, categoria, tiempo_preparacion,
                        tiempo_coccion, dificultad, margen_sugerido
                        FROM recetas WHERE id = ?""",
                (receta_id,)
            )
            
            if not row:
                return None
                
            return {
                'id': row[0],
                'nombre': row[1],
                'porciones': row[2],
                'categoria': row[3],
                'tiempo_preparacion': row[4],
                'tiempo_coccion': row[5],
                'dificultad': row[6],
                'margen_sugerido': row[7]
            }
        except Exception as e:
            logger.error(f"Error al obtener receta con ID {receta_id}: {e}")
            return None
    
    def get_by_name(self, nombre: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene una receta por su nombre.
        
        Args:
            nombre: Nombre de la receta a buscar
            
        Returns:
            Diccionario con datos de la receta o None si no existe
        """
        try:
            row = self.db_manager.fetch_one(
                """SELECT id, nombre, porciones, categoria, tiempo_preparacion,
                        tiempo_coccion, dificultad, margen_sugerido
                        FROM recetas WHERE nombre = ?""",
                (nombre,)
            )
            
            if not row:
                return None
                
            return {
                'id': row[0],
                'nombre': row[1],
                'porciones': row[2],
                'categoria': row[3],
                'tiempo_preparacion': row[4],
                'tiempo_coccion': row[5],
                'dificultad': row[6],
                'margen_sugerido': row[7]
            }
        except Exception as e:
            logger.error(f"Error al obtener receta con nombre '{nombre}': {e}")
            return None
    
    def create(self, receta_data: Dict[str, Any]) -> int:
        """
        Crea una nueva receta en la base de datos.
        
        Args:
            receta_data: Diccionario con datos de la receta
            
        Returns:
            ID de la receta creada o -1 si hay error
        """
        try:
            # Obtener margen_sugerido o usar valor predeterminado
            margen_sugerido = receta_data.get('margen_sugerido', 30.0)
            
            cursor = self.db_manager.execute_query(
                """INSERT INTO recetas 
                    (nombre, porciones, categoria, tiempo_preparacion,
                    tiempo_coccion, dificultad, margen_sugerido) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    receta_data['nombre'],
                    receta_data['porciones'],
                    receta_data['categoria'],
                    receta_data['tiempo_preparacion'],
                    receta_data['tiempo_coccion'],
                    receta_data['dificultad'],
                    margen_sugerido
                )
            )
            
            return cursor.lastrowid
        except Exception as e:
            logger.error(f"Error al crear receta: {e}")
            return -1
    
    def update(self, receta_id, receta_data):
        """
        Actualiza una receta existente.
        
        Args:
            receta_id: ID de la receta a actualizar
            receta_data: Diccionario con los datos actualizados
            
        Returns:
            bool: True si la actualización fue exitosa, False en caso contrario
        """
        try:
            # Verificar que la receta existe
            receta_existente = self.get_by_id(receta_id)
            if not receta_existente:
                print(f"Error: Receta con ID {receta_id} no encontrada")
                return False

            # Preparar la consulta SQL para actualizar
            query = """
            UPDATE recetas 
            SET nombre = ?, porciones = ?, categoria = ?, 
                tiempo_preparacion = ?, tiempo_coccion = ?, dificultad = ?
            WHERE id = ?
            """
            
            # Ejecutar la consulta
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (
                    receta_data['nombre'], 
                    receta_data['porciones'], 
                    receta_data['categoria'], 
                    receta_data['tiempo_preparacion'],
                    receta_data['tiempo_coccion'],
                    receta_data['dificultad'],
                    receta_id
                ))
                conn.commit()
                
                # Verificar si la actualización fue exitosa
                if cursor.rowcount > 0:
                    print(f"Receta {receta_id} actualizada correctamente")
                    return True
                else:
                    print(f"No se realizaron cambios en la receta {receta_id}")
                    # Considerar como exitoso si no se hicieron cambios
                    return True
                    
        except Exception as e:
            print(f"Error al actualizar receta: {str(e)}")
            return False
    
    def delete(self, receta_id: int) -> bool:
        """
        Elimina una receta por su ID.
        
        Args:
            receta_id: ID de la receta a eliminar
            
        Returns:
            True si la eliminación fue exitosa, False en caso contrario
        """
        try:
            # Primero eliminar ingredientes asociados
            self.db_manager.execute_query(
                "DELETE FROM ingredientes WHERE receta_id = ?",
                (receta_id,)
            )
            
            # Luego eliminar la receta
            self.db_manager.execute_query(
                "DELETE FROM recetas WHERE id = ?",
                (receta_id,)
            )
            
            return True
        except Exception as e:
            logger.error(f"Error al eliminar receta {receta_id}: {e}")
            return False
    
    def get_costo_total(self, receta_id: int) -> float:
        """
        Calcula el costo total de una receta sumando los costos de sus ingredientes.
        
        Args:
            receta_id: ID de la receta
            
        Returns:
            Costo total de la receta
        """
        try:
            row = self.db_manager.fetch_one(
                """SELECT SUM(i.cantidad * ins.precio / ins.contenido_neto * (100 / COALESCE(ins.rendimiento, 100.0)))
                   FROM ingredientes i
                   JOIN insumos ins ON i.insumo_id = ins.id
                   WHERE i.receta_id = ?""",
                (receta_id,)
            )
            
            if row and row[0] is not None:
                return float(row[0])
            return 0.0
        except Exception as e:
            logger.error(f"Error al calcular costo total para receta {receta_id}: {e}")
            return 0.0
    
    def get_ingredient_details(self, receta_id: int) -> List[Dict[str, Any]]:
        """
        Obtiene los detalles de los ingredientes de una receta.
        
        Args:
            receta_id: ID de la receta
            
        Returns:
            Lista de ingredientes con detalles como nombre, cantidad, costo, etc.
        """
        try:
            rows = self.db_manager.fetch_all(
                """SELECT i.id, i.insumo_id, i.cantidad, 
                          ins.nombre, ins.unidad, ins.precio, ins.contenido_neto,
                          COALESCE(ins.rendimiento, 100.0) as rendimiento
                   FROM ingredientes i
                   JOIN insumos ins ON i.insumo_id = ins.id
                   WHERE i.receta_id = ?
                   ORDER BY ins.nombre""",
                (receta_id,)
            )
            
            return [
                {
                    'id': row[0],
                    'insumo_id': row[1],
                    'cantidad': row[2],
                    'nombre': row[3],
                    'unidad': row[4],
                    'precio_unitario': row[5] / row[6] if row[6] > 0 else 0,
                    'costo': (row[2] * (row[5] / row[6] if row[6] > 0 else 0)) * (100 / row[7]),  # Ajuste por rendimiento
                    'contenido_neto': row[6],
                    'rendimiento': row[7]  # Incluir rendimiento en los resultados
                }
                for row in rows
            ]
        except Exception as e:
            logger.error(f"Error al obtener ingredientes para receta {receta_id}: {e}")
            return []

#############################################################
# REPOSITORIO DE INGREDIENTES
#############################################################

class IngredienteRepository:
    """
    Repositorio para gestionar ingredientes en la base de datos.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Inicializa el repositorio con una conexión a la base de datos.
        
        Args:
            db_manager: Instancia de DatabaseManager para acceso a la BD
        """
        self.db_manager = db_manager
        
    def get_by_receta_id(self, receta_id: int) -> List[Dict[str, Any]]:
        """
        Obtiene los ingredientes de una receta.
        
        Args:
            receta_id: ID de la receta
            
        Returns:
            Lista de ingredientes de la receta
        """
        try:
            rows = self.db_manager.fetch_all(
                """SELECT i.id, i.insumo_id, i.cantidad, 
                          ins.nombre, ins.unidad, ins.precio, ins.contenido_neto
                   FROM ingredientes i
                   JOIN insumos ins ON i.insumo_id = ins.id
                   WHERE i.receta_id = ?
                   ORDER BY i.id""",
                (receta_id,)
            )
            
            resultado = []
            for row in rows:
                precio_unitario = row[5] / row[6] if row[6] > 0 else 0
                costo = row[2] * precio_unitario
                resultado.append({
                    'id': row[0],
                    'insumo_id': row[1],
                    'cantidad': row[2],
                    'nombre': row[3],
                    'unidad': row[4],
                    'precio_unitario': precio_unitario,
                    'costo': costo
                })
                
            return resultado
        except Exception as e:
            logger.error(f"Error al obtener ingredientes para receta {receta_id}: {e}")
            return []
            
    def add_ingrediente(self, receta_id: int, insumo_id: int, cantidad: float) -> int:
        """
        Añade un ingrediente a una receta.
        
        Args:
            receta_id: ID de la receta
            insumo_id: ID del insumo
            cantidad: Cantidad del insumo
            
        Returns:
            ID del ingrediente añadido o -1 si hay error
        """
        try:
            cursor = self.db_manager.execute_query(
                "INSERT INTO ingredientes (receta_id, insumo_id, cantidad) VALUES (?, ?, ?)",
                (receta_id, insumo_id, cantidad)
            )
            return cursor.lastrowid
        except Exception as e:
            logger.error(f"Error al añadir ingrediente: {e}")
            return -1
            
    def update_ingrediente(self, ingrediente_id: int, cantidad: float) -> bool:
        """
        Actualiza un ingrediente existente.
        
        Args:
            ingrediente_id: ID del ingrediente a actualizar
            cantidad: Nueva cantidad del ingrediente
            
        Returns:
            True si la actualización fue exitosa, False en caso contrario
        """
        try:
            self.db_manager.execute_query(
                "UPDATE ingredientes SET cantidad = ? WHERE id = ?",
                (cantidad, ingrediente_id)
            )
            return True
        except Exception as e:
            logger.error(f"Error al actualizar ingrediente {ingrediente_id}: {e}")
            return False
            
    def delete_ingrediente(self, ingrediente_id: int) -> bool:
        """
        Elimina un ingrediente por su ID.
        
        Args:
            ingrediente_id: ID del ingrediente a eliminar
            
        Returns:
            True si la eliminación fue exitosa, False en caso contrario
        """
        try:
            self.db_manager.execute_query(
                "DELETE FROM ingredientes WHERE id = ?",
                (ingrediente_id,)
            )
            return True
        except Exception as e:
            logger.error(f"Error al eliminar ingrediente {ingrediente_id}: {e}")
            return False
            
    def delete_by_receta_id(self, receta_id: int) -> bool:
        """
        Elimina todos los ingredientes de una receta.
        
        Args:
            receta_id: ID de la receta
            
        Returns:
            True si la eliminación fue exitosa, False en caso contrario
        """
        try:
            self.db_manager.execute_query(
                "DELETE FROM ingredientes WHERE receta_id = ?",
                (receta_id,)
            )
            return True
        except Exception as e:
            logger.error(f"Error al eliminar ingredientes para receta {receta_id}: {e}")
            return False
            
    def delete_all_by_receta(self, receta_id):
        """
        Elimina todos los ingredientes asociados a una receta específica.
        
        Args:
            receta_id (int): ID de la receta cuyos ingredientes se eliminarán
            
        Returns:
            bool: True si se eliminaron los ingredientes correctamente, False en caso contrario
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM ingredientes WHERE receta_id = ?", (receta_id,))
                conn.commit()
                print(f"Ingredientes de receta {receta_id} eliminados correctamente")
                return True
        except Exception as e:
            print(f"Error al eliminar ingredientes de receta: {e}")
            logger.error(f"Error al eliminar ingredientes para receta {receta_id}: {e}")
            return False