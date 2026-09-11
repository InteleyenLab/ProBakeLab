"""
Configuración centralizada de logging para toda la aplicación.
Este módulo proporciona una configuración consistente para todos los componentes.
"""

import logging
import os
from pathlib import Path

# Configurar formato estándar para los logs
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Crear directorio para logs si no existe
log_dir = Path(__file__).parent.parent / 'logs'
os.makedirs(log_dir, exist_ok=True)

# Configuración básica de logging
logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(log_dir / "app.log"),
        logging.StreamHandler()
    ]
)

# Obtener logger principal que será importado por otros módulos
logger = logging.getLogger('costos_app')

def get_logger(name):
    """
    Obtiene un logger configurado para un módulo específico.
    
    Args:
        name (str): Nombre del módulo que solicita el logger
        
    Returns:
        Logger: Objeto logger configurado
    """
    return logging.getLogger(name)