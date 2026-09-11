from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                            QPushButton, QMessageBox, QFormLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap
import os

from config import USERS, LOGIN_MESSAGE, LOGIN_TITLE, APP_NAME

class LoginDialog(QDialog):
    """
    Diálogo de inicio de sesión para la aplicación.
    Verifica las credenciales contra usuarios predefinidos.
    """
    
    def __init__(self, parent=None):
        """Inicializa el diálogo de inicio de sesión."""
        super().__init__(parent)
        
        # Atributos principales
        self.authenticated = False
        self.username = ""
        
        # Inicializar interfaz
        self._setup_ui()
        self._connect_signals()
        
        # Configurar entrada inicial
        self.username_edit.setFocus()
    
    def _setup_ui(self):
        """Configura la interfaz del diálogo de login."""
        # Configuración de ventana
        self.setWindowTitle(LOGIN_TITLE)
        self.setMinimumWidth(400)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        
        # Layout principal
        main_layout = QVBoxLayout(self)
        
        # 1. Logo (si existe)
        self._setup_logo(main_layout)
        
        # 2. Título y mensaje
        self._setup_header(main_layout)
        
        # 3. Formulario
        self._setup_form(main_layout)
        
        # 4. Botones
        self._setup_buttons(main_layout)
    
    def _setup_logo(self, parent_layout):
        """Configura y añade el logo (si existe)."""
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
                                "assets", "logo.png")
        
        if os.path.exists(logo_path):
            logo_layout = QHBoxLayout()
            logo_label = QLabel()
            pixmap = QPixmap(logo_path)
            logo_label.setPixmap(pixmap.scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            logo_layout.addWidget(logo_label, alignment=Qt.AlignCenter)
            parent_layout.addLayout(logo_layout)
    
    def _setup_header(self, parent_layout):
        """Configura y añade el título y mensaje de bienvenida."""
        # Título
        title_label = QLabel(APP_NAME)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 14, QFont.Bold))
        parent_layout.addWidget(title_label)
        
        # Mensaje de bienvenida
        welcome_label = QLabel(LOGIN_MESSAGE)
        welcome_label.setAlignment(Qt.AlignCenter)
        parent_layout.addWidget(welcome_label)
    
    def _setup_form(self, parent_layout):
        """Configura y añade el formulario de inicio de sesión."""
        form_layout = QFormLayout()
        
        # Campo de usuario
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("Nombre de usuario")
        form_layout.addRow("Usuario:", self.username_edit)
        
        # Campo de contraseña
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Contraseña")
        self.password_edit.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Contraseña:", self.password_edit)
        
        parent_layout.addLayout(form_layout)
    
    def _setup_buttons(self, parent_layout):
        """Configura y añade los botones de acción."""
        button_layout = QHBoxLayout()
        
        # Botón de iniciar sesión
        self.login_button = QPushButton("Iniciar sesión")
        self.login_button.setDefault(True)
        
        # Botón de cancelar
        self.cancel_button = QPushButton("Cancelar")
        
        # Añadir botones al layout
        button_layout.addWidget(self.login_button)
        button_layout.addWidget(self.cancel_button)
        
        parent_layout.addLayout(button_layout)
    
    def _connect_signals(self):
        """Conecta las señales de los componentes."""
        self.login_button.clicked.connect(self.check_credentials)
        self.cancel_button.clicked.connect(self.reject)
        self.username_edit.returnPressed.connect(self._focus_password_or_login)
        self.password_edit.returnPressed.connect(self.check_credentials)
    
    def _focus_password_or_login(self):
        """Función auxiliar para mover el foco entre campos con tecla Enter."""
        if self.username_edit.text() and not self.password_edit.text():
            self.password_edit.setFocus()
        else:
            self.check_credentials()
    
    def check_credentials(self):
        """Verifica las credenciales ingresadas contra los usuarios configurados."""
        username = self.username_edit.text().strip()
        password = self.password_edit.text()
        
        # Verificar credenciales
        if not username or not password:
            self._show_auth_error("Por favor, complete todos los campos.")
            return
            
        if username in USERS and USERS[username] == password:
            self.authenticated = True
            self.username = username
            self.accept()
        else:
            self._show_auth_error("Usuario o contraseña incorrectos.")
    
    def _show_auth_error(self, message):
        """Muestra un mensaje de error y resetea el campo de contraseña."""
        QMessageBox.warning(
            self,
            "Error de autenticación",
            f"{message}\nPor favor, intente nuevamente."
        )
        self.password_edit.clear()
        self.password_edit.setFocus()