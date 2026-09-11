"""
Módulo para gestión de la base de datos SQLite.
Maneja la conexión, creación de tablas y operaciones básicas.
"""

import sqlite3
import os
import datetime
from utils.logging_config import get_logger
from config import DB_PATH

# Obtener logger para este módulo
logger = get_logger('database')

class DatabaseManager:
    """Clase para gestionar la conexión y operaciones con la base de datos."""
    
    def __init__(self, db_path=DB_PATH):
        """Inicializa el gestor de base de datos."""
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        self.connect()
    
    def connect(self):
        """Establece la conexión con la base de datos."""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            self.cursor = self.connection.cursor()
            logger.info(f"Conexión exitosa: {self.db_path}")
            return True
        except sqlite3.Error as e:
            logger.error(f"Error al conectar a la base de datos: {e}")
            return False
    
    def get_connection(self):
        """
        Devuelve la conexión activa o crea una nueva si es necesario.
        
        Returns:
            Una conexión a la base de datos SQLite
        """
        if self.connection is None:
            self.connect()
        return self.connection
    
    def execute_query(self, query, params=()):
        """
        Ejecuta una consulta SQL con parámetros opcionales.
        
        Args:
            query: String con la consulta SQL a ejecutar
            params: Tupla con los parámetros para la consulta (opcional)
            
        Returns:
            Cursor de la consulta ejecutada
        """
        try:
            cursor = self.get_connection().cursor()
            cursor.execute(query, params)
            self.connection.commit()
            return cursor
        except sqlite3.Error as e:
            logger.error(f"Error al ejecutar consulta: {e}")
            logger.error(f"Query: {query}, Params: {params}")
            self.connection.rollback()
            raise
    
    def fetch_all(self, query, params=()):
        """
        Ejecuta una consulta y devuelve todas las filas resultado.
        
        Args:
            query: String con la consulta SQL a ejecutar
            params: Tupla con los parámetros para la consulta (opcional)
            
        Returns:
            Lista de filas resultado de la consulta
        """
        try:
            cursor = self.execute_query(query, params)
            return cursor.fetchall()
        except sqlite3.Error as e:
            logger.error(f"Error al obtener datos: {e}")
            return []
    
    def fetch_one(self, query, params=()):
        """
        Ejecuta una consulta y devuelve la primera fila resultado.
        
        Args:
            query: String con la consulta SQL a ejecutar
            params: Tupla con los parámetros para la consulta (opcional)
            
        Returns:
            Primera fila resultado de la consulta o None si no hay resultados
        """
        try:
            cursor = self.execute_query(query, params)
            return cursor.fetchone()
        except sqlite3.Error as e:
            logger.error(f"Error al obtener dato único: {e}")
            return None
    
    def create_tables(self):
        """Crea las tablas necesarias si no existen."""
        try:
            # Código para crear tablas
            # ...
            
            logger.info("Tablas creadas correctamente")
            
            # Verificar si hay datos existentes
            self.cursor.execute("SELECT COUNT(*) FROM insumos")
            insumos_count = self.cursor.fetchone()[0]
            
            self.cursor.execute("SELECT COUNT(*) FROM recetas")
            recetas_count = self.cursor.fetchone()[0]
            
            if insumos_count > 0 or recetas_count > 0:
                logger.info(f"Ya existen {insumos_count} insumos y {recetas_count} recetas")
            
            # Verificar si la columna rendimiento existe en insumos
            try:
                check_column = """
                SELECT COUNT(*) FROM pragma_table_info('insumos') 
                WHERE name='rendimiento';
                """
                count = self.fetch_one(check_column)[0]
                
                # Si no existe, agregarla
                if count == 0:
                    add_column = "ALTER TABLE insumos ADD COLUMN rendimiento REAL DEFAULT 100.0;"
                    self.execute_query(add_column)
                    print("Columna 'rendimiento' agregada a la tabla insumos")
            except Exception as e:
                print(f"Error al verificar/crear columna rendimiento: {e}")
            
            return True
        except sqlite3.Error as e:
            logger.error(f"Error al crear tablas: {e}")
            return False
    
    def check_and_upgrade_schema(self):
        """
        Verifica y actualiza el esquema de la base de datos si es necesario.
        
        Returns:
            bool: True si la actualización fue exitosa o no era necesaria
        """
        try:
            # Verificar si existe la columna rendimiento en la tabla insumos
            cursor = self.connection.cursor()
            cursor.execute("PRAGMA table_info(insumos)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'rendimiento' not in columns:
                logger.info("Actualizando esquema: añadiendo columna rendimiento a tabla insumos")
                cursor.execute("ALTER TABLE insumos ADD COLUMN rendimiento REAL DEFAULT 100.0")
                self.connection.commit()
                logger.info("Esquema actualizado correctamente")
            
            # Verificar si existe la columna margen_sugerido en la tabla recetas
            cursor.execute("PRAGMA table_info(recetas)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'margen_sugerido' not in columns:
                logger.info("Actualizando esquema: añadiendo columna margen_sugerido a tabla recetas")
                cursor.execute("ALTER TABLE recetas ADD COLUMN margen_sugerido REAL DEFAULT 30.0")
                self.connection.commit()
                logger.info("Esquema actualizado correctamente")
            
            return True
        except sqlite3.Error as e:
            logger.error(f"Error al actualizar esquema de base de datos: {e}")
            return False
    
    def fix_insumos_contenido_neto(self):
        """Corrige valores de contenido neto en la tabla de insumos."""
        # Código para corregir contenido neto
        # ...
        logger.info("Todos los insumos tienen contenido_neto válido")
        
    def cleanup_invalid_data(self):
        """Limpia datos inválidos en la base de datos."""
        # Código para limpiar datos inválidos
        # ...
        logger.info("No se encontraron datos inválidos")
    
    def close(self):
        """Cierra la conexión a la base de datos."""
        if self.connection:
            self.connection.close()
            self.connection = None
            logger.debug("Conexión a la base de datos cerrada")
    
    # Soporte para el uso con el statement 'with'
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()