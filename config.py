"""
Archivo de configuración central para la aplicación de cálculo de costos.
Contiene constantes y ajustes generales utilizados en toda la aplicación.
"""

import os
import sys
import tempfile
import logging
from pathlib import Path

# Verificar si estamos en modo ejecutable
def is_frozen():
    """Determina si estamos ejecutando desde un archivo PyInstaller"""
    return getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS')

# Obtiene la ruta base (ya sea en desarrollo o como ejecutable)
def get_base_dir():
    if is_frozen():
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

# Configuración de la base de datos
DB_NAME = 'recetas.db'

# Configuración de la aplicación
APP_NAME = "iRecipe"
APP_VERSION = "1.0.0"
APP_AUTHOR = "HomeLab"

# Dimensiones de ventana por defecto
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800

# Rutas para directorios de datos
if is_frozen():
    # Si estamos en modo ejecutable, usamos directorio del usuario
    user_data_dir = os.path.join(os.path.expanduser("~"), f".{APP_NAME}")
    os.makedirs(user_data_dir, exist_ok=True)
    
    DB_PATH = os.path.join(user_data_dir, "recetas.db")
    EXPORT_DIR = os.path.join(user_data_dir, "exports")
    LOG_DIR = os.path.join(user_data_dir, "logs")
    BACKUP_DIR = os.path.join(user_data_dir, "backups")
else:
    # En desarrollo, usamos las rutas relativas
    DB_PATH = os.path.join(get_base_dir(), "recetas.db")
    EXPORT_DIR = os.path.join(get_base_dir(), "exports")
    LOG_DIR = os.path.join(get_base_dir(), "logs")
    BACKUP_DIR = os.path.join(get_base_dir(), "backups")

# Crear directorios si no existen
for directory in [EXPORT_DIR, LOG_DIR, BACKUP_DIR]:
    os.makedirs(directory, exist_ok=True)

# Configuración de logging
LOG_LEVEL = logging.INFO
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = os.path.join(LOG_DIR, 'app.log')

# Configuraciones para cálculos
DEFAULT_MARGIN = 30.0  # Margen de utilidad por defecto (80%)
DEFAULT_PORTIONS = 1   # Número de porciones por defecto
DEFAULT_PREP_TIME = 30 # Tiempo de preparación por defecto (minutos)
DEFAULT_COOK_TIME = 45 # Tiempo de cocción por defecto (minutos)

# Valores por defecto para costos de producción
DEFAULT_MONTHLY_SALARY = 1400000  # Salario mensual por defecto (COP)
DEFAULT_MONTHLY_SERVICES = 500000  # Costo mensual de servicios (COP)
DEFAULT_WORKDAYS_PER_MONTH = 30   # Días laborables por mes
# Eliminada la constante DEFAULT_HOURS_PER_DAY
DEFAULT_INDIRECT_COSTS = 2000      # Otros costos indirectos por unidad

# Listas de unidades y categorías
UNIDADES_ESTANDAR = [
    "Kg", "Gr", "Lb", "Oz",                  # Peso
    "Lt", "Ml", "Taza", "cucharada", "tsp",  # Volumen
    "pza", "unidad", "paquete",              # Conteo
    "manojo", "rama", "rebanada"             # Otros
]

CATEGORIAS_POSTRES = [
    "Pastel", 
    "Torta", 
    "Galletas", 
    "Helado", 
    "Mousse", 
    "Flan", 
    "Pay", 
    "Brownie", 
    "Cheesecake", 
    "Cupcake", 
    "Pastelillo", 
    "Gelatina", 
    "Pudín", 
    "Profiteroles", 
    "Macarons"
]

NIVELES_DIFICULTAD = ["Fácil", "Intermedio", "Difícil", "Profesional"]

# Formatos para exportación
DEFAULT_EXPORT_EXTENSION = "xlsx"

# Configuración de usuarios
USERS = {
    "admin": "Admin123",
    "usuario": "usuario",
    "dpalomino": "1122334455",
    # Puedes añadir más usuarios según necesites
}

# Mensaje para mostrar en el diálogo de login
LOGIN_MESSAGE = "Ingrese sus credenciales para acceder al sistema"

# Título de la ventana de login
LOGIN_TITLE = "Acceso a iRecipe"