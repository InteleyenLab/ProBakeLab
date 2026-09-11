import sys
import logging
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, QVBoxLayout, 
                           QWidget, QMessageBox, QStatusBar, QShortcut, QAction, QMenuBar)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QKeySequence, QIcon

from data.database import DatabaseManager
from data.repository import InsumoRepository, RecetaRepository, IngredienteRepository
from ui.precios_tab import PreciosTab
from ui.receta_tab import RecetaTab
from ui.costos_tab import CostosTab
# Modificar la importación para incluir APP_VERSION
from config import APP_NAME, APP_VERSION, WINDOW_WIDTH, WINDOW_HEIGHT

logger = logging.getLogger('main_window')

class MainWindow(QMainWindow):
    """
    Ventana principal de la aplicación.
    Contiene las diferentes pestañas y gestiona la base de datos.
    """
    
    #############################################################
    # INICIALIZACIÓN
    #############################################################
    
    def __init__(self):
        super().__init__()
        
        # Inicialización de componentes
        self._init_database()
        self._init_repositories()
        self._init_ui()
        self._setup_shortcuts()
        self.setup_menu()
        
        logger.info("Ventana principal inicializada")
    
    def _init_database(self):
        """Inicializa la conexión a la base de datos y su estructura"""
        try:
            self.db_manager = DatabaseManager()
            self.db_manager.create_tables()
            self.db_manager.check_and_upgrade_schema()
            logger.info("Base de datos inicializada correctamente")
        except Exception as e:
            logger.error(f"Error al configurar base de datos: {e}")
            QMessageBox.critical(self, "Error de base de datos", 
                               f"Error al configurar la base de datos: {e}")
    
    def _init_repositories(self):
        """Inicializa los repositorios para acceso a datos"""
        self.insumo_repository = InsumoRepository(self.db_manager)
        self.receta_repository = RecetaRepository(self.db_manager)
        self.ingrediente_repository = IngredienteRepository(self.db_manager)
        logger.debug("Repositorios inicializados")
    
    #############################################################
    # INTERFAZ DE USUARIO
    #############################################################
    
    def _init_ui(self):
        """Configura la interfaz de usuario principal"""
        # Configuración de la ventana
        self.setWindowTitle(APP_NAME)
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Crear y configurar pestañas
        self.tabs = QTabWidget()
        self._create_tabs()
        main_layout.addWidget(self.tabs)
        
        # Barra de estado
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Aplicación lista")
    
    def _create_tabs(self):
        """Crea las pestañas de la aplicación"""
        # Instanciar pestañas
        self.precios_tab = PreciosTab(self.db_manager, self.insumo_repository)
        self.receta_tab = RecetaTab(
            self.db_manager,
            self.receta_repository,
            self.ingrediente_repository,
            self.insumo_repository
        )
        self.costos_tab = CostosTab(self.db_manager)
        
        # Agregar pestañas al widget
        self.tabs.addTab(self.precios_tab, "Tabla de Precios")
        self.tabs.addTab(self.receta_tab, "Receta Estándar")
        self.tabs.addTab(self.costos_tab, "Costos de Producción")
    
    def _setup_shortcuts(self):
        """Configura los atajos de teclado de la aplicación"""
        shortcuts = [
            (QKeySequence("Ctrl+S"), self.guardar_cambios_activos),
            (QKeySequence("Ctrl+N"), self.crear_nueva_receta)
        ]
        
        for key, function in shortcuts:
            shortcut = QShortcut(key, self)
            shortcut.activated.connect(function)
    
    def setup_menu(self):
        """Configura la barra de menú de la aplicación"""
        # Crear la barra de menú
        menu_bar = self.menuBar()
        
        # Menú Archivo
        file_menu = menu_bar.addMenu('&Archivo')
        
        # Acción Nueva Receta
        new_recipe_action = QAction(QIcon('icons/new.png'), 'Nueva &Receta', self)
        new_recipe_action.setShortcut('Ctrl+N')
        new_recipe_action.setStatusTip('Crear una nueva receta')
        new_recipe_action.triggered.connect(self.on_new_recipe)
        file_menu.addAction(new_recipe_action)
        
        # Acción Importar
        import_action = QAction('&Importar Datos...', self)
        import_action.setStatusTip('Importar datos desde archivo CSV')
        import_action.triggered.connect(self.on_import_data)
        file_menu.addAction(import_action)
        
        # Acción Exportar
        export_action = QAction('&Exportar Datos...', self)
        export_action.setStatusTip('Exportar datos a archivo CSV')
        export_action.triggered.connect(self.on_export_data)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        # Acción Salir
        exit_action = QAction('&Salir', self)
        exit_action.setShortcut('Alt+F4')
        exit_action.setStatusTip('Salir de la aplicación')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Menú Editar
        edit_menu = menu_bar.addMenu('&Editar')
        
        # Acción Preferencias
        preferences_action = QAction('&Preferencias', self)
        preferences_action.setStatusTip('Configurar preferencias de la aplicación')
        preferences_action.triggered.connect(self.on_preferences)
        edit_menu.addAction(preferences_action)
        
        # Menú Ver
        view_menu = menu_bar.addMenu('&Ver')
        
        # Acción Refrescar
        refresh_action = QAction('&Refrescar', self)
        refresh_action.setShortcut('F5')
        refresh_action.setStatusTip('Actualizar datos')
        refresh_action.triggered.connect(self.on_refresh)
        view_menu.addAction(refresh_action)
        
        # Menú Herramientas
        tools_menu = menu_bar.addMenu('&Herramientas')
        
        # Acción Respaldo de Base de Datos
        backup_action = QAction('&Respaldo de Base de Datos', self)
        backup_action.setStatusTip('Crear copia de seguridad de la base de datos')
        backup_action.triggered.connect(self.on_create_backup)
        tools_menu.addAction(backup_action)
        
        # Acción Restaurar Base de Datos
        restore_action = QAction('&Restaurar Base de Datos', self)
        restore_action.setStatusTip('Restaurar base de datos desde copia de seguridad')
        restore_action.triggered.connect(self.on_restore_backup)
        tools_menu.addAction(restore_action)
        
        # Menú Ayuda
        help_menu = menu_bar.addMenu('A&yuda')
        
        # Acción Manual de Usuario
        manual_action = QAction('&Manual de Usuario', self)
        manual_action.setStatusTip('Mostrar manual de usuario')
        manual_action.triggered.connect(self.on_show_manual)
        help_menu.addAction(manual_action)
        
        help_menu.addSeparator()
        
        # Acción Acerca de
        about_action = QAction('&Acerca de', self)
        about_action.setStatusTip('Mostrar información sobre la aplicación')
        about_action.triggered.connect(self.on_about)
        help_menu.addAction(about_action)
    
    #############################################################
    # MANEJADORES DE EVENTOS
    #############################################################
    
    def closeEvent(self, event):
        """Maneja el evento de cierre de la ventana principal"""
        reply = QMessageBox.question(
            self, 
            'Confirmar salida',
            '¿Está seguro de que desea salir?',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            logger.info("Aplicación cerrada por el usuario")
            event.accept()
        else:
            event.ignore()
    
    #############################################################
    # ACCIONES DE USUARIO
    #############################################################
    
    def guardar_cambios_activos(self):
        """Guarda los cambios en la pestaña actual"""
        current_tab = self.tabs.currentWidget()
        
        if hasattr(current_tab, 'guardar_cambios'):
            current_tab.guardar_cambios()
            self.statusBar.showMessage("Cambios guardados")
        elif hasattr(current_tab, 'guardar_o_actualizar_receta'):
            current_tab.guardar_o_actualizar_receta()
            self.statusBar.showMessage("Receta guardada")
        else:
            self.statusBar.showMessage("No hay cambios para guardar en esta pestaña")
            
        logger.debug(f"Cambios guardados en pestaña: {self.tabs.tabText(self.tabs.currentIndex())}")

    def crear_nueva_receta(self):
        """Crea una nueva receta navegando a la pestaña correspondiente"""
        # Buscar y activar la pestaña de recetas
        for i in range(self.tabs.count()):
            if isinstance(self.tabs.widget(i), RecetaTab):
                # Cambiar a la pestaña
                self.tabs.setCurrentIndex(i)
                receta_tab = self.tabs.widget(i)
                
                # Iniciar nueva receta
                receta_tab.editor_receta.setCurrentIndex(0)  # "Nueva receta..."
                receta_tab.cargar_receta_para_editar()
                
                self.statusBar.showMessage("Nueva receta creada")
                logger.debug("Nueva receta iniciada")
                break

    # Métodos para manejar las acciones del menú
    def on_new_recipe(self):
        """Crea una nueva receta"""
        print("Nueva receta")
        # TODO: Implementar creación de nueva receta
        self.statusBar.showMessage("Función 'Nueva receta' no implementada", 3000)

    def on_import_data(self):
        """Importa datos desde archivo CSV"""
        print("Importar datos")
        # TODO: Implementar importación
        self.statusBar.showMessage("Función 'Importar datos' no implementada", 3000)

    def on_export_data(self):
        """Exporta datos a archivo CSV"""
        print("Exportar datos")
        # TODO: Implementar exportación
        self.statusBar.showMessage("Función 'Exportar datos' no implementada", 3000)

    def on_preferences(self):
        """Muestra diálogo de preferencias"""
        print("Preferencias")
        # TODO: Implementar diálogo de preferencias
        self.statusBar.showMessage("Función 'Preferencias' no implementada", 3000)

    def on_refresh(self):
        """Actualiza los datos en la aplicación"""
        print("Refrescar datos")
        # TODO: Implementar actualización de datos
        self.statusBar.showMessage("Actualizando datos...", 1000)

    def on_create_backup(self):
        """Crea copia de seguridad de la base de datos"""
        from PyQt5.QtWidgets import QFileDialog
        import shutil
        import datetime
        import os
        from config import BACKUP_DIR, DB_PATH
        
        try:
            # Crear directorio de respaldos si no existe
            os.makedirs(BACKUP_DIR, exist_ok=True)
            
            # Obtener ruta para guardar el archivo
            fecha_actual = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_archivo = f"recetas_backup_{fecha_actual}.db"
            ruta_sugerida = os.path.join(BACKUP_DIR, nombre_archivo)
            
            ruta_guardar, _ = QFileDialog.getSaveFileName(
                self,
                "Guardar copia de seguridad",
                ruta_sugerida,
                "Archivos de base de datos (*.db)"
            )
            
            if ruta_guardar:
                # Verificar que la base de datos existe
                if not os.path.exists(DB_PATH):
                    raise FileNotFoundError(f"No se encuentra la base de datos en {DB_PATH}")
                
                # Crear copia de seguridad
                shutil.copy2(DB_PATH, ruta_guardar)
                
                self.statusBar.showMessage(f"Copia de seguridad creada en: {ruta_guardar}", 5000)
                logger.info(f"Copia de seguridad creada: {ruta_guardar}")
        except Exception as e:
            logger.error(f"Error al crear copia de seguridad: {e}")
            QMessageBox.critical(
                self,
                "Error de respaldo",
                f"No se pudo crear la copia de seguridad: {str(e)}"
            )

    def on_restore_backup(self):
        """Restaura la base de datos desde copia de seguridad"""
        from PyQt5.QtWidgets import QFileDialog
        import shutil
        import os
        
        try:
            # Obtener archivo de respaldo
            ruta_respaldo, _ = QFileDialog.getOpenFileName(
                self,
                "Seleccionar archivo de respaldo",
                "",
                "Archivos de base de datos (*.db)"
            )
            
            if ruta_respaldo:
                # Confirmar restauración
                reply = QMessageBox.warning(
                    self,
                    "Confirmar restauración",
                    "La restauración sobrescribirá la base de datos actual.\n"
                    "Se recomienda crear una copia de seguridad antes de continuar.\n\n"
                    "¿Desea continuar con la restauración?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No
                )
                
                if reply == QMessageBox.Yes:
                    # Obtener ruta de la base de datos actual
                    from config import DB_PATH
                    
                    # Crear copia de seguridad automática antes de restaurar
                    import datetime
                    backup_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups")
                    os.makedirs(backup_dir, exist_ok=True)
                    fecha_actual = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    auto_backup = os.path.join(backup_dir, f"auto_backup_before_restore_{fecha_actual}.db")
                    shutil.copy2(DB_PATH, auto_backup)
                    
                    # Restaurar desde el respaldo
                    shutil.copy2(ruta_respaldo, DB_PATH)
                    
                    # Mostrar mensaje y reiniciar la aplicación
                    QMessageBox.information(
                        self,
                        "Restauración completada",
                        "La base de datos ha sido restaurada. La aplicación necesita reiniciarse."
                    )
                    logger.info(f"Base de datos restaurada desde: {ruta_respaldo}")
                    
                    # Reiniciar aplicación
                    QApplication.quit()
                    QApplication.exit(0)  # Código para reinicio
        except Exception as e:
            logger.error(f"Error al restaurar copia de seguridad: {e}")
            QMessageBox.critical(
                self,
                "Error de restauración",
                f"No se pudo restaurar la base de datos: {str(e)}"
            )

    def on_show_manual(self):
        """Muestra el manual de usuario"""
        try:
            import os
            import webbrowser
            from utils.resource_helper import extract_temp_resource
            
            # Extraer manual a un archivo temporal (funciona tanto en desarrollo como en ejecutable)
            manual_path = extract_temp_resource("docs/manual.html")
            
            if manual_path and os.path.exists(manual_path):
                webbrowser.open('file://' + os.path.abspath(manual_path))
                self.statusBar.showMessage("Abriendo manual de usuario...", 3000)
            else:
                # Si no se puede acceder al manual, mostrar mensaje básico de ayuda
                QMessageBox.information(
                    self,
                    "Manual de Usuario",
                    """<h3>Manual de Usuario</h3>
                    <p>El manual completo no está disponible en este momento.</p>
                    <h4>Instrucciones básicas:</h4>
                    <ul>
                        <li><b>Pestaña Tabla de Precios</b>: Gestione los insumos y sus precios</li>
                        <li><b>Pestaña Receta Estándar</b>: Cree y modifique recetas</li>
                        <li><b>Pestaña Costos de Producción</b>: Calcule costos y precios de venta</li>
                    </ul>
                    <p>Para más información, contacte al soporte técnico.</p>"""
                )
                self.statusBar.showMessage("Manual de usuario mostrado", 3000)
        except Exception as e:
            logger.error(f"Error al mostrar el manual: {e}")
            self.statusBar.showMessage("Error al abrir el manual de usuario", 3000)

    def on_about(self):
        """Muestra información sobre la aplicación"""
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.about(
            self,
            f"Acerca de {APP_NAME}",
            f"""<h2>iRecipe v{APP_VERSION}</h2>
            <p>Aplicación especializada para el cálculo de costos de recetas de repostería profesional.</p>
            <p>Diseñada específicamente para reposteros profesionales, escuelas de gastronomía y empresas del sector.</p>
            <p>Funcionalidades:</p>
            <ul>
                <li>Control preciso de costos de ingredientes</li>
                <li>Estandarización de recetas</li>
                <li>Cálculo de márgenes de rentabilidad</li>
                <li>Gestión de precios variables</li>
            </ul>
            <p>Software desarrollado con tecnología de vanguardia para garantizar precisión y eficiencia.</p>
            <p>Soluciones innovadoras para el sector gastronómico.</p>
            <p>&copy; 2025 HomeLab</p>
            <p>Cartagena, Colombia</p>
            <p>WhatsApp: +57 319 381 6380</p>
            <p><a href='mailto:info@homelab.com.co'>info@homelab.com.co</a></p>"""
        )

def main():
    """Función principal para iniciar la aplicación"""
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())