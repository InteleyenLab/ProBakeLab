import sqlite3
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
                           QTableWidget, QTableWidgetItem, QPushButton, QHeaderView,
                           QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from datetime import datetime

from data.database import DatabaseManager
from data.repository import InsumoRepository
from utils.formatters import format_precio, extraer_numero
from config import UNIDADES_ESTANDAR
from utils.ui_styles import aplicar_filas_alternadas, aplicar_estilo_tabla_completo

class PreciosTab(QWidget):
    """
    Pestaña para gestionar la tabla de precios de insumos.
    Permite agregar, editar, eliminar y actualizar los precios de los insumos
    que se utilizarán en las recetas.
    """
    
    #############################################################
    # INICIALIZACIÓN
    #############################################################
    
    def __init__(self, db_manager=None, insumo_repository=None):
        super().__init__()
        self.db_manager = db_manager or DatabaseManager()
        self.insumo_repository = insumo_repository or InsumoRepository(self.db_manager)
        self.unidades_estandar = UNIDADES_ESTANDAR
        
        self.setup_ui()
        self.cargar_insumos()
    
    #############################################################
    # INTERFAZ DE USUARIO
    #############################################################
    
    def setup_ui(self):
        """Configura la interfaz de usuario para la pestaña de precios"""
        layout = QVBoxLayout()
        
        # Encabezado
        header_label = QLabel("Tabla de Precios de Insumos")
        header_label.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(header_label)
        
        # Botones para administrar insumos
        layout.addLayout(self._crear_layout_botones())
        
        # Tabla de precios
        self.tabla_precios = self._crear_tabla_precios()
        layout.addWidget(self.tabla_precios)
        
        # Estado
        self.statusLabel = QLabel()
        self.statusLabel.setStyleSheet("color: #666;")
        layout.addWidget(self.statusLabel)
        
        # Botón de depuración (opcional)
        debug_button = QPushButton("Contar insumos en BD")
        debug_button.clicked.connect(self.contar_insumos)
        layout.addWidget(debug_button)
        
        self.setLayout(layout)
    
    def _crear_layout_botones(self):
        """Crea el layout de botones para la gestión de insumos"""
        button_layout = QHBoxLayout()
        
        self.btn_agregar = QPushButton("Agregar Insumo")
        self.btn_eliminar = QPushButton("Eliminar Insumo")
        self.btn_actualizar = QPushButton("Actualizar Precios")
        
        self.btn_agregar.clicked.connect(self.agregar_insumo)
        self.btn_eliminar.clicked.connect(self.eliminar_insumo)
        self.btn_actualizar.clicked.connect(self.guardar_cambios)
        
        button_layout.addWidget(self.btn_agregar)
        button_layout.addWidget(self.btn_eliminar)
        button_layout.addWidget(self.btn_actualizar)
        
        return button_layout
    
    def _crear_tabla_precios(self):
        """Crea y configura la tabla de precios"""
        tabla = QTableWidget()
        tabla.setColumnCount(7)  # Aumentamos a 7 para incluir la columna de rendimiento
        tabla.setHorizontalHeaderLabels([
            "ID", "Insumo", "Contenido Neto", "Unidad", "Rendimiento (%)", "Precio ($)", "Fecha Act."
        ])
        
        # Configurar anchura de columnas
        tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        tabla.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        tabla.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        tabla.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Columna de rendimiento
        
        # Conectar señales
        tabla.cellClicked.connect(self.manejar_clic_celda)
        tabla.itemSelectionChanged.connect(self.on_row_selection)
        
        # Aplicar el estilo de filas alternadas
        aplicar_estilo_tabla_completo(tabla)
        
        return tabla
    
    #############################################################
    # CARGA Y GESTIÓN DE DATOS
    #############################################################
    
    def cargar_insumos(self):
        """Carga los insumos desde el repositorio a la tabla"""
        try:
            # Obtener todos los insumos
            insumos = self.insumo_repository.get_all()
            insumos.sort(key=lambda x: x['id'])
            
            # Configurar tabla
            self.tabla_precios.setRowCount(len(insumos))
            
            # Llenar la tabla con los datos
            for fila, insumo in enumerate(insumos):
                self._llenar_fila_insumo(fila, insumo)
            
            self.mostrar_estado(f"{len(insumos)} insumos cargados")
            self.tabla_precios.sortItems(0, Qt.AscendingOrder)
            
        except Exception as e:
            self._mostrar_error("Error al cargar insumos", e)
    
    def _llenar_fila_insumo(self, fila, insumo):
        """Llena una fila de la tabla con los datos del insumo"""
        # ID formateado a 4 dígitos
        id_formateado = str(insumo['id']).zfill(4)
        
        # Crear y establecer items de texto
        self.tabla_precios.setItem(fila, 0, QTableWidgetItem(id_formateado))
        self.tabla_precios.setItem(fila, 1, QTableWidgetItem(insumo['nombre']))
        self.tabla_precios.setItem(fila, 2, QTableWidgetItem(str(insumo['contenido_neto'])))
        
        # Columna de rendimiento (con valor por defecto 100% si no está definido)
        rendimiento = insumo.get('rendimiento', 100)
        self.tabla_precios.setItem(fila, 4, QTableWidgetItem(str(rendimiento)))
        
        self.tabla_precios.setItem(fila, 5, QTableWidgetItem(format_precio(insumo['precio'])))
        self.tabla_precios.setItem(fila, 6, QTableWidgetItem(insumo['fecha_actualizacion']))
        
        # Crear ComboBox para unidad
        combo_unidad = self._crear_combo_unidad(fila, insumo['unidad'])
        self.tabla_precios.setCellWidget(fila, 3, combo_unidad)
    
    def _crear_combo_unidad(self, fila, unidad_actual=None):
        """Crea un ComboBox con las unidades estándar"""
        combo_unidad = QComboBox()
        combo_unidad.addItems(self.unidades_estandar)
        
        # Seleccionar la unidad correspondiente
        if unidad_actual:
            indice = combo_unidad.findText(unidad_actual)
            if indice >= 0:
                combo_unidad.setCurrentIndex(indice)
        
        # Conectar señal de cambio
        combo_unidad.currentTextChanged.connect(
            lambda texto, f=fila, c=3: self.actualizar_celda_unidad(f, c, texto)
        )
        
        return combo_unidad
    
    #############################################################
    # ACCIONES DE USUARIO
    #############################################################
    
    def agregar_insumo(self):
        """Agrega una nueva fila a la tabla para un nuevo insumo"""
        try:
            # Agregar una nueva fila
            row_position = self.tabla_precios.rowCount()
            self.tabla_precios.insertRow(row_position)
            
            # Añadir celdas por defecto
            self.tabla_precios.setItem(row_position, 0, QTableWidgetItem("-"))
            self.tabla_precios.setItem(row_position, 1, QTableWidgetItem(""))
            self.tabla_precios.setItem(row_position, 2, QTableWidgetItem("1000"))  # Valor predeterminado
            self.tabla_precios.setItem(row_position, 4, QTableWidgetItem("100"))   # 100% de rendimiento por defecto
            self.tabla_precios.setItem(row_position, 5, QTableWidgetItem(format_precio(0.00)))
            self.tabla_precios.setItem(row_position, 6, QTableWidgetItem(datetime.now().strftime("%Y-%m-%d")))
            
            # Crear ComboBox de unidad con "Gr" por defecto
            combo_unidad = self._crear_combo_unidad(row_position, "Gr")
            self.tabla_precios.setCellWidget(row_position, 3, combo_unidad)
            
            # Enfocar celda de nombre para editar
            self.tabla_precios.setCurrentCell(row_position, 1)
            self.tabla_precios.editItem(self.tabla_precios.item(row_position, 1))
            
            self.mostrar_estado("Insumo agregado. Complete los datos antes de guardar.")
            
        except Exception as e:
            self._mostrar_error("Error al agregar insumo", e)
    
    def eliminar_insumo(self):
        """Elimina el insumo seleccionado de la tabla y base de datos"""
        current_row = self.tabla_precios.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Eliminar insumo", "Por favor, seleccione un insumo para eliminar.")
            return
        
        try:
            id_item = self.tabla_precios.item(current_row, 0)
            
            # Si es una fila nueva (sin ID real)
            if id_item.text() == "-":
                self.tabla_precios.removeRow(current_row)
                self.mostrar_estado("Fila eliminada.")
                return
            
            insumo_id = int(id_item.text())
            
            # Verificar si el insumo está siendo usado en alguna receta
            if self._insumo_en_uso(insumo_id):
                return
            
            # Confirmar eliminación
            if not self._confirmar_eliminacion():
                return
                
            # Eliminar de la base de datos
            if self._eliminar_insumo_db(insumo_id):
                self.tabla_precios.removeRow(current_row)
                self.mostrar_estado("Insumo eliminado correctamente.")
            
        except Exception as e:
            self._mostrar_error("Error al eliminar insumo", e)
    
    def _insumo_en_uso(self, insumo_id):
        """Verifica si un insumo está siendo usado en recetas"""
        query = "SELECT COUNT(*) FROM ingredientes WHERE insumo_id = ?"
        result = self.db_manager.fetch_one(query, (insumo_id,))
        
        if result and result[0] > 0:
            QMessageBox.warning(self, "No se puede eliminar", 
                              f"Este insumo está siendo utilizado en {result[0]} recetas. Elimine primero esas referencias.")
            return True
        return False
    
    def _confirmar_eliminacion(self):
        """Solicita confirmación para eliminar un insumo"""
        confirmacion = QMessageBox.question(
            self, "Confirmar eliminación",
            "¿Está seguro de que desea eliminar este insumo?\nEsta acción no se puede deshacer.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        return confirmacion == QMessageBox.Yes
    
    def _eliminar_insumo_db(self, insumo_id):
        """Elimina un insumo de la base de datos"""
        try:
            return self.insumo_repository.delete(insumo_id)
        except sqlite3.IntegrityError as e:
            QMessageBox.warning(self, "Error de integridad", 
                              "No se puede eliminar este insumo porque está referenciado en otras tablas.")
        except Exception as e:
            self._mostrar_error("Error al eliminar de la base de datos", e)
        return False
    
    def guardar_cambios(self):
        """Guarda todos los cambios realizados en la tabla de insumos"""
        try:
            actualizados = 0
            nuevos = 0
            
            for fila in range(self.tabla_precios.rowCount()):
                try:
                    # Procesar cada fila
                    result = self._procesar_fila(fila)
                    if result == "new":
                        nuevos += 1
                    elif result == "updated":
                        actualizados += 1
                        
                except Exception as row_error:
                    QMessageBox.warning(self, "Error en fila", f"Error al procesar fila {fila+1}: {str(row_error)}")
            
            # Actualizar conteo de insumos
            insumos = self.insumo_repository.get_all()
            total_insumos = len(insumos)
            
            # Mostrar resultado
            self._mostrar_resultado_guardado(nuevos, actualizados, total_insumos)
            
        except Exception as e:
            self._mostrar_error("Error al guardar cambios", e)
    
    def _procesar_fila(self, fila):
        """Procesa una fila de la tabla y guarda los cambios"""
        # Extraer datos de la fila
        id_item = self.tabla_precios.item(fila, 0)
        nombre_item = self.tabla_precios.item(fila, 1)
        contenido_neto_item = self.tabla_precios.item(fila, 2)
        rendimiento_item = self.tabla_precios.item(fila, 4)  # Nuevo item de rendimiento
        precio_item = self.tabla_precios.item(fila, 5)       # Ahora en la columna 5
        combo_unidad = self.tabla_precios.cellWidget(fila, 3)
        
        # Validar datos básicos
        if not all([id_item, nombre_item, contenido_neto_item, rendimiento_item, precio_item, combo_unidad]):
            return None
            
        nombre = nombre_item.text().strip()
        if not nombre:
            return None
            
        # Validar contenido neto
        contenido_neto = self._validar_contenido_neto(fila, contenido_neto_item)
        if contenido_neto is None:
            return None
            
        # Validar rendimiento
        rendimiento = self._validar_rendimiento(fila, rendimiento_item)
        if rendimiento is None:
            return None
            
        # Preparar datos del insumo
        insumo_data = {
            'nombre': nombre,
            'contenido_neto': contenido_neto,
            'unidad': combo_unidad.currentText(),
            'rendimiento': rendimiento,  # Agregamos el rendimiento
            'precio': extraer_numero(precio_item.text())
        }
        
        # Es un nuevo insumo o uno existente?
        es_nuevo = id_item.text() == "-" or not id_item.text()
        
        if es_nuevo:
            # Verificar duplicados y crear nuevo insumo
            return self._crear_insumo(fila, insumo_data)
        else:
            # Actualizar insumo existente
            return self._actualizar_insumo(fila, id_item.text(), insumo_data)
    
    def _validar_contenido_neto(self, fila, contenido_neto_item):
        """Valida el contenido neto del insumo"""
        try:
            contenido_neto = float(contenido_neto_item.text() or "0")
            if contenido_neto <= 0:
                QMessageBox.warning(self, "Dato inválido", 
                                 f"El contenido neto en la fila {fila+1} debe ser mayor que cero.")
                return None
            return contenido_neto
        except ValueError:
            QMessageBox.warning(self, "Dato inválido", 
                              f"El contenido neto en la fila {fila+1} no es un número válido.")
            return None
    
    def _validar_rendimiento(self, fila, rendimiento_item):
        """Valida el rendimiento del insumo (debe estar entre 1% y 100%)"""
        try:
            rendimiento = float(rendimiento_item.text() or "100")
            if rendimiento <= 0 or rendimiento > 100:
                QMessageBox.warning(self, "Dato inválido", 
                                 f"El rendimiento en la fila {fila+1} debe estar entre 1 y 100%.")
                return None
            return rendimiento
        except ValueError:
            QMessageBox.warning(self, "Dato inválido", 
                              f"El rendimiento en la fila {fila+1} no es un número válido.")
            return None
    
    def _crear_insumo(self, fila, insumo_data):
        """Crea un nuevo insumo o actualiza uno existente con el mismo nombre"""
        # Asegurarse de que el rendimiento esté incluido en insumo_data
        print(f"Datos del insumo a crear: {insumo_data}")
        
        nombre = insumo_data['nombre']
        insumo_existente = self.insumo_repository.get_by_name(nombre)
        
        if insumo_existente:
            # Preguntar si actualizar el existente
            respuesta = QMessageBox.question(
                self, "Nombre duplicado",
                f"Ya existe un insumo llamado '{nombre}'.\n¿Desea actualizarlo en lugar de crear uno nuevo?",
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
            )
            
            if respuesta == QMessageBox.Cancel:
                return None
            elif respuesta == QMessageBox.Yes:
                # Actualizar insumo existente
                if self.insumo_repository.update(insumo_existente['id'], insumo_data):
                    id_formateado = str(insumo_existente['id']).zfill(4)
                    self.tabla_precios.setItem(fila, 0, QTableWidgetItem(id_formateado))
                    self.tabla_precios.setItem(fila, 6, QTableWidgetItem(datetime.now().strftime("%Y-%m-%d")))
                    return "updated"
                return None
        
        # Crear nuevo insumo
        try:
            insumo_id = self.insumo_repository.create(insumo_data)
            if insumo_id > 0:
                id_formateado = str(insumo_id).zfill(4)
                self.tabla_precios.setItem(fila, 0, QTableWidgetItem(id_formateado))
                self.tabla_precios.setItem(fila, 6, QTableWidgetItem(datetime.now().strftime("%Y-%m-%d")))
                return "new"
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Error de integridad", "El nombre del insumo ya existe en la base de datos.")
        except Exception as e:
            self._mostrar_error("Error al crear insumo", e)
            
        return None
    
    def _actualizar_insumo(self, fila, id_text, insumo_data):
        """Actualiza un insumo existente"""
        try:
            insumo_id = int(id_text)
            
            # Asegurar que el rendimiento esté presente
            if 'rendimiento' not in insumo_data or insumo_data['rendimiento'] is None:
                insumo_data['rendimiento'] = 100
                print(f"Corrigiendo: Rendimiento no presente, establecido a 100%")
                
            if self.insumo_repository.update(insumo_id, insumo_data):
                self.tabla_precios.setItem(fila, 6, QTableWidgetItem(datetime.now().strftime("%Y-%m-%d")))
                return "updated"
        except ValueError:
            QMessageBox.warning(self, "Error de valor", "ID de insumo inválido.")
        except Exception as e:
            self._mostrar_error("Error al actualizar insumo", e)
        return None
    
    def _mostrar_resultado_guardado(self, nuevos, actualizados, total_insumos):
        """Muestra el resultado de guardar cambios"""
        self.mostrar_estado(f"Cambios guardados: {nuevos} nuevos, {actualizados} actualizados. Total: {total_insumos} insumos.")
        
        if nuevos > 0 or actualizados > 0:
            QMessageBox.information(self, "Actualizar insumos", 
                                  f"Se han guardado los cambios correctamente.\n"
                                  f"Insumos nuevos: {nuevos}\n"
                                  f"Insumos actualizados: {actualizados}\n"
                                  f"Total de insumos: {total_insumos}")
    
    #############################################################
    # MÉTODOS DE INTERFAZ Y UTILIDAD
    #############################################################
    
    def manejar_clic_celda(self, fila, columna):
        """Responde a clics en celdas específicas de la tabla"""
        # No hacer nada para la columna de unidad (ya tiene un ComboBox)
        if columna == 3:
            return
            
        # Si se hace clic en una celda editable
        if columna in (1, 2, 4, 5):  # Nombre, Contenido Neto, Rendimiento, Precio
            self.tabla_precios.editItem(self.tabla_precios.item(fila, columna))
    
    def actualizar_celda_unidad(self, fila, columna, texto):
        """Actualiza el valor de la celda cuando se selecciona una unidad"""
        # Este método existe para mantener la compatibilidad con conexiones de señales
        # pero no requiere implementación actual
        pass
    
    def mostrar_estado(self, mensaje):
        """Muestra un mensaje de estado en la parte inferior de la pestaña"""
        self.statusLabel.setText(mensaje)
    
    def on_row_selection(self):
        """Resalta la fila seleccionada"""
        for row in range(self.tabla_precios.rowCount()):
            is_selected = row == self.tabla_precios.currentRow()
            background = QColor(220, 230, 255) if is_selected else QColor(255, 255, 255)
            
            for col in range(self.tabla_precios.columnCount()):
                item = self.tabla_precios.item(row, col)
                if item:
                    item.setBackground(background)
    
    def _mostrar_error(self, titulo, excepcion):
        """Muestra un mensaje de error estándar"""
        mensaje = str(excepcion)
        QMessageBox.critical(self, titulo, f"{titulo}: {mensaje}")
        self.mostrar_estado(f"Error: {mensaje}")
    
    #############################################################
    # MÉTODOS DE DEPURACIÓN
    #############################################################
    
    def contar_insumos(self):
        """Método de depuración para contar insumos en la BD"""
        try:
            # Contar directamente en la BD
            count_db = self.db_manager.fetch_one("SELECT COUNT(*) FROM insumos")[0]
            
            # Contar a través del repositorio
            insumos = self.insumo_repository.get_all()
            count_repo = len(insumos)
            
            # Contar filas en la tabla
            count_table = self.tabla_precios.rowCount()
            
            QMessageBox.information(self, "Conteo de insumos", 
                                  f"Insumos en la base de datos: {count_db}\n"
                                  f"Insumos en el repositorio: {count_repo}\n"
                                  f"Filas en la tabla: {count_table}")
        except Exception as e:
            self._mostrar_error("Error al contar insumos", e)