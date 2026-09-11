import os
import sys
import tempfile
import shutil
import logging

logger = logging.getLogger('resource_helper')

def is_frozen():
    """Determina si estamos ejecutando desde un archivo PyInstaller"""
    return getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS')

def get_base_dir():
    """Obtiene el directorio base de la aplicación"""
    if is_frozen():
        return sys._MEIPASS
    else:
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_resource_path(relative_path):
    """
    Obtiene la ruta absoluta a un recurso, ya sea en desarrollo o en ejecutable.
    
    Args:
        relative_path: Ruta relativa al recurso desde la raíz del proyecto
        
    Returns:
        Ruta absoluta al recurso
    """
    base_path = get_base_dir()
    return os.path.join(base_path, relative_path)

def extract_temp_resource(relative_path):
    """
    Extrae un recurso del ejecutable a un archivo temporal para poder accederlo.
    Útil para archivos que deben ser accedidos por su ruta (como HTMLs o PDFs).
    
    Args:
        relative_path: Ruta relativa al recurso desde la raíz del proyecto
        
    Returns:
        Ruta al archivo temporal
    """
    try:
        resource_path = get_resource_path(relative_path)
        
        # Verificar que el recurso existe
        if not os.path.exists(resource_path):
            logger.error(f"Recurso no encontrado: {resource_path}")
            return None
        
        # Crear un archivo temporal con la misma extensión
        _, ext = os.path.splitext(relative_path)
        temp_file = tempfile.NamedTemporaryFile(suffix=ext, delete=False)
        temp_file.close()
        
        # Copiar el contenido del recurso al archivo temporal
        shutil.copy2(resource_path, temp_file.name)
        
        logger.debug(f"Recurso extraído a: {temp_file.name}")
        return temp_file.name
    except Exception as e:
        logger.error(f"Error al extraer recurso {relative_path}: {e}")
        return None