"""
Punto de entrada principal para la aplicación de cálculo de costos de recetas.
Inicia la interfaz gráfica y maneja la configuración inicial.
"""
import os
import sys
import shutil
from utils.logging_config import get_logger, logger as app_logger
from PyQt5.QtWidgets import QApplication, QDialog
from PyQt5.QtCore import Qt

from ui.main_window import MainWindow
from data.database import DatabaseManager
from config import APP_NAME, APP_VERSION, DB_PATH, is_frozen

# Obtener el logger para el módulo main
logger = get_logger('main')

def check_environment():
    """Verifica que el entorno esté correctamente configurado."""
    try:
        # Preparar directorio para la base de datos
        db_dir = os.path.dirname(DB_PATH)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
            logger.info(f"Directorio para base de datos creado: {db_dir}")
        
        # Verificar o crear base de datos
        if not os.path.exists(DB_PATH):
            logger.info(f"Base de datos no encontrada. Se creará una nueva en: {DB_PATH}")
            
            # Si estamos en modo ejecutable, copiar la base de datos empaquetada
            if is_frozen():
                from utils.resource_helper import get_resource_path
                template_db_path = get_resource_path("recetas.db")
                if os.path.exists(template_db_path):
                    shutil.copy2(template_db_path, DB_PATH)
                    logger.info(f"Base de datos plantilla copiada desde el ejecutable")
        
        # Inicializar y verificar base de datos
        db_manager = DatabaseManager()
        db_manager.create_tables()
        db_manager.fix_insumos_contenido_neto()
        db_manager.cleanup_invalid_data()
        
        logger.info("Conexión a la base de datos establecida correctamente")
        return True
        
    except Exception as e:
        logger.error(f"Error al verificar el entorno: {e}")
        return False

def run_app():
    """Inicia la aplicación con interfaz gráfica."""
    try:
        print("Iniciando aplicación...")
        logger.info(f"Iniciando {APP_NAME} v{APP_VERSION}")
        
        # Verificar el entorno
        if not check_environment():
            logger.error("Fallo en la verificación del entorno. Abortando.")
            return 1
        
        print("Creando aplicación Qt...")
        # Inicializar aplicación Qt
        app = QApplication(sys.argv)
        
        print("Mostrando diálogo de login...")
        # Autenticación de usuario
        from ui.login_dialog import LoginDialog
        login_dialog = LoginDialog()
        
        if login_dialog.exec_() == QDialog.Accepted and login_dialog.authenticated:
            # Lanzar ventana principal si la autenticación es correcta
            logger.info(f"Usuario autenticado: {login_dialog.username}")
            
            window = MainWindow()
            window.show()
            window.statusBar.showMessage(f"Bienvenido, {login_dialog.username}")
            
            return app.exec_()
        else:
            logger.info("Autenticación cancelada o fallida")
            return 1
        
    except Exception as e:
        logger.critical(f"Error fatal en la aplicación: {e}", exc_info=True)
        return 1

if __name__ == "__main__":
    sys.exit(run_app())