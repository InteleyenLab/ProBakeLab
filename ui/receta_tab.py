from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
                           QFormLayout, QLineEdit, QTableWidget, QTableWidgetItem,
                           QPushButton, QHeaderView, QSpinBox, QMessageBox, QDialog,
                           QListWidget, QInputDialog)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
import sqlite3

from data.database import DatabaseManager
from data.repository import RecetaRepository, IngredienteRepository, InsumoRepository
from utils.formatters import format_precio, extraer_numero
from config import DEFAULT_PREP_TIME, DEFAULT_COOK_TIME, UNIDADES_ESTANDAR, CATEGORIAS_POSTRES, NIVELES_DIFICULTAD


class RecetaTab(QWidget):
    """
    Pestaña para la creación y edición de recetas estándar.
    Permite definir los ingredientes, cantidades y calcular los costos asociados.
    """
    
    #############################################################
    # INICIALIZACIÓN
    #############################################################
    
    def __init__(self, db_manager=None, receta_repository=None, ingrediente_repository=None, insumo_repository=None):
        super().__init__()
        # Inicializar repositorios
        self.db_manager = db_manager or DatabaseManager()
        self.receta_repository = receta_repository or RecetaRepository(self.db_manager)
        self.ingrediente_repository = ingrediente_repository or IngredienteRepository(self.db_manager)
        self.insumo_repository = insumo_repository or InsumoRepository(self.db_manager)
        
        # Estado
        self.receta_actual = None  # ID de la receta actual (None para nueva receta)
        self._guardando_receta = False  # Bandera para evitar operaciones duplicadas
        # Interfaz
        self.setup_ui()
        self.cargar_recetas_guardadas()
        self.cargar_recetas_guardadas()
    
    #############################################################
    # INTERFAZ DE USUARIO
    #############################################################
    
    def setup_ui(self):
        """Configura la interfaz de usuario para la pestaña de recetas"""
        layout = QVBoxLayout()
        
        # 1. Selector de receta y botones
        layout.addLayout(self._crear_selector_recetas())
        
        # 2. Formulario de datos básicos
        layout.addLayout(self._crear_formulario_receta())
        
        # 3. Tabla de ingredientes
        layout.addWidget(QLabel("Ingredientes:"))
        
        self.tabla_ingredientes = self._crear_tabla_ingredientes()
        self.tabla_ingredientes.itemSelectionChanged.connect(self.on_row_selection)
        
        layout.addWidget(self.tabla_ingredientes)
        
        # 4. Botones de gestión de ingredientes
        layout.addLayout(self._crear_botones_ingredientes())
        
        # 5. Resumen de costos
        layout.addLayout(self._crear_resumen_costos())
        
        # 6. Botones de acción
        layout.addWidget(self._crear_boton("Calcular Costos", self.calcular_costos_receta))
        layout.addWidget(self._crear_boton("Guardar Receta", self.guardar_o_actualizar_receta))
        
        self.setLayout(layout)
    
    def _crear_selector_recetas(self):
        """Crea el selector de recetas con sus botones"""
        selector_layout = QHBoxLayout()
        
        selector_layout.addWidget(QLabel("Seleccionar receta para editar:"))
        
        self.editor_receta = QComboBox()
        self.editor_receta.addItem("Nueva receta...")
        selector_layout.addWidget(self.editor_receta)
        
        selector_layout.addWidget(self._crear_boton("Cargar receta", self.cargar_receta_para_editar))
        selector_layout.addWidget(self._crear_boton("Eliminar receta", self.eliminar_receta))
        
        return selector_layout
    
    def _crear_formulario_receta(self):
        """Crea el formulario para los datos básicos de la receta"""
        form = QFormLayout()
        
        # Nombre de la receta
        self.receta_nombre = QLineEdit()
        form.addRow("Nombre del postre:", self.receta_nombre)
        
        # Porciones
        self.receta_porciones = QSpinBox()
        self.receta_porciones.setRange(1, 1000)
        self.receta_porciones.setValue(4)
        form.addRow("Número de porciones:", self.receta_porciones)
        
        # Categoría
        self.receta_categoria = QComboBox()
        self.receta_categoria.addItems(CATEGORIAS_POSTRES)
        form.addRow("Tipo de postre:", self.receta_categoria)
        
        # Tiempos
        self.tiempo_preparacion = QSpinBox()
        self.tiempo_preparacion.setRange(1, 1000)
        self.tiempo_preparacion.setValue(DEFAULT_PREP_TIME)
        self.tiempo_preparacion.setSuffix(" min")
        form.addRow("Tiempo de preparación:", self.tiempo_preparacion)
        
        self.tiempo_coccion = QSpinBox()
        self.tiempo_coccion.setRange(0, 1000)
        self.tiempo_coccion.setValue(DEFAULT_COOK_TIME)
        self.tiempo_coccion.setSuffix(" min")
        form.addRow("Tiempo de cocción:", self.tiempo_coccion)
        
        # Dificultad
        self.dificultad = QComboBox()
        self.dificultad.addItems(NIVELES_DIFICULTAD)
        form.addRow("Dificultad:", self.dificultad)
        
        return form
    
    def _crear_botones_ingredientes(self):
        """Crea los botones para gestionar ingredientes"""
        botones = QHBoxLayout()
        botones.addWidget(self._crear_boton("Agregar Ingrediente", self.agregar_ingrediente))
        botones.addWidget(self._crear_boton("Eliminar Ingrediente", self.eliminar_ingrediente))
        return botones
    
    def _crear_resumen_costos(self):
        """Crea el resumen de costos"""
        resumen = QFormLayout()
        
        self.costo_total = QLabel(format_precio(0.00))
        self.costo_porcion = QLabel(format_precio(0.00))
        
        resumen.addRow("Costo total de la receta:", self.costo_total)
        resumen.addRow("Costo por porción:", self.costo_porcion)
        
        return resumen
    
    def _crear_boton(self, texto, funcion):
        """Crea un botón con el texto y función especificados"""
        boton = QPushButton(texto)
        boton.clicked.connect(funcion)
        return boton
    
    #############################################################
    # GESTIÓN DE RECETAS
    #############################################################
    
    def cargar_recetas_guardadas(self):
        """Carga las recetas disponibles en el combobox de selección"""
        try:
            # Guardar selección actual
            texto_actual = self.editor_receta.currentText()
            
            # Reiniciar combobox
            self.editor_receta.clear()
            self.editor_receta.addItem("Nueva receta...")
            
            # Obtener y añadir recetas
            recetas = self.receta_repository.get_all()
            if recetas:
                for receta in recetas:
                    self.editor_receta.addItem(receta['nombre'])
            
            # Restaurar selección si es posible
            idx = self.editor_receta.findText(texto_actual)
            if idx >= 0:
                self.editor_receta.setCurrentIndex(idx)
                
        except Exception as e:
            self._mostrar_error("Error al cargar recetas", e)
    
    def cargar_receta_para_editar(self):
        """Carga los datos de la receta seleccionada para edición"""
        receta_seleccionada = self.editor_receta.currentText()
        
        if receta_seleccionada == "Nueva receta...":
            self._limpiar_formulario()
            return
        
        try:
            # Obtener la receta de la base de datos
            receta_data = self.receta_repository.get_by_name(receta_seleccionada)
            if not receta_data:
                QMessageBox.warning(self, "Error", "No se encontró la receta seleccionada.")
                return
            
            # Cargar datos básicos
            self._cargar_datos_receta(receta_data)
            
            # Cargar ingredientes
            self._cargar_ingredientes(receta_data['id'])
            
            # Guardar referencia a la receta actual
            self.receta_actual = receta_data['id']
            
            # Calcular costos automáticamente
            self.calcular_costos_receta()
            
        except Exception as e:
            self._mostrar_error("Error al cargar la receta", e)
    
    def _limpiar_formulario(self):
        """Limpia el formulario para una nueva receta"""
        self.receta_nombre.clear()
        self.receta_porciones.setValue(4)
        self.receta_categoria.setCurrentIndex(0)
        self.tiempo_preparacion.setValue(DEFAULT_PREP_TIME)
        self.tiempo_coccion.setValue(DEFAULT_COOK_TIME)
        self.dificultad.setCurrentIndex(1)  # Intermedio
        self.tabla_ingredientes.setRowCount(0)
        self.costo_total.setText(format_precio(0.00))
        self.costo_porcion.setText(format_precio(0.00))
    
    def _cargar_datos_receta(self, receta_data):
        """Carga los datos básicos de una receta en el formulario"""
        self.receta_nombre.setText(receta_data['nombre'])
        self.receta_porciones.setValue(receta_data['porciones'])
        
        # Buscar índices en los combos
        self._seleccionar_item_combo(self.receta_categoria, receta_data['categoria'])
        self._seleccionar_item_combo(self.dificultad, receta_data['dificultad'])
        
        # Cargar tiempos
        self.tiempo_preparacion.setValue(receta_data['tiempo_preparacion'])
        self.tiempo_coccion.setValue(receta_data['tiempo_coccion'])
    
    def _seleccionar_item_combo(self, combo, texto):
        """Selecciona un ítem en un combobox por su texto"""
        idx = combo.findText(texto)
        if idx >= 0:
            combo.setCurrentIndex(idx)
    
    def _cargar_ingredientes(self, receta_id):
        """Carga los ingredientes de una receta en la tabla"""
        ingredientes = self.ingrediente_repository.get_by_receta_id(receta_id)
        self.tabla_ingredientes.setRowCount(0)
        
        for ingrediente in ingredientes:
            row_position = self.tabla_ingredientes.rowCount()
            self.tabla_ingredientes.insertRow(row_position)
            self.tabla_ingredientes.setItem(row_position, 0, QTableWidgetItem(ingrediente['nombre']))
            self.tabla_ingredientes.setItem(row_position, 1, QTableWidgetItem(str(ingrediente['cantidad'])))
            self.tabla_ingredientes.setItem(row_position, 2, QTableWidgetItem(ingrediente['unidad']))
            self.tabla_ingredientes.setItem(row_position, 3, QTableWidgetItem(format_precio(ingrediente['precio_unitario'])))
            self.tabla_ingredientes.setItem(row_position, 4, QTableWidgetItem(format_precio(ingrediente['costo'])))
    
    def guardar_o_actualizar_receta(self):
        """Guarda una nueva receta o actualiza una existente en la base de datos"""
        nombre = self.receta_nombre.text()
        if not nombre:
            QMessageBox.warning(self, "Guardar receta", "Por favor, ingrese un nombre para el postre.")
            return
        
        try:
            # Preparar datos de la receta
            receta_data = self._obtener_datos_receta()
            
            # Mostrar modo de operación para diagnóstico
            modo = "actualizar" if self.receta_actual else "crear nuevo"
            print(f"Operación: {modo} - ID: {self.receta_actual}")
            
            # Crear o actualizar la receta
            receta_id, mensaje = self._guardar_receta(receta_data)
            if receta_id <= 0:
                return
            
            # Guardar ingredientes
            self._guardar_ingredientes(receta_id)
            
            # Mostrar mensaje de éxito
            QMessageBox.information(self, "Guardar receta", mensaje)
            
            # Actualizar estado
            self.receta_actual = receta_id
            self.cargar_recetas_guardadas()
            
        except Exception as e:
            self._mostrar_error("Error al guardar la receta", e)
    
    def _obtener_datos_receta(self):
        """Obtiene los datos de la receta del formulario"""
        return {
            'nombre': self.receta_nombre.text(),
            'porciones': self.receta_porciones.value(),
            'categoria': self.receta_categoria.currentText(),
            'tiempo_preparacion': self.tiempo_preparacion.value(),
            'tiempo_coccion': self.tiempo_coccion.value(),
            'dificultad': self.dificultad.currentText()
        }
    
    def _guardar_receta(self, receta_data):
        """Guarda o actualiza la receta y devuelve su ID y un mensaje"""
        try:
            if self.receta_actual:
                # Verificación adicional del ID de receta
                print(f"Intentando actualizar receta con ID: {self.receta_actual} (tipo: {type(self.receta_actual)})")
                if not isinstance(self.receta_actual, int) or self.receta_actual <= 0:
                    QMessageBox.warning(self, "Error", f"ID de receta inválido: {self.receta_actual}")
                    return -1, ""
                
                # Verificar que los datos son correctos antes de actualizar
                if not receta_data or not receta_data.get('nombre'):
                    QMessageBox.warning(self, "Error", "Datos de receta incompletos")
                    return -1, ""
                
                # Actualizar receta existente
                try:
                    print(f"Enviando datos para actualizar: {receta_data}")
                    result = self.receta_repository.update(self.receta_actual, receta_data)
                    print(f"Resultado de update: {result} (tipo: {type(result)})")
                    
                    # Verificar el resultado independientemente de su tipo
                    if result is True or (isinstance(result, int) and result > 0):
                        print(f"Receta actualizada correctamente, ID: {self.receta_actual}")
                        
                        # Eliminar ingredientes antiguos
                        self.ingrediente_repository.delete_all_by_receta(self.receta_actual)
                        return self.receta_actual, f"Postre '{receta_data['nombre']}' actualizado correctamente."
                    else:
                        print(f"Fallo al actualizar receta: {self.receta_actual}. Resultado: {result}")
                        QMessageBox.warning(self, "Error", f"No se pudo actualizar la receta: {receta_data['nombre']}")
                        return -1, ""
                except Exception as e:
                    print(f"Excepción al actualizar: {str(e)}")
                    import traceback
                    print(traceback.format_exc())
                    QMessageBox.warning(self, "Error de actualización", f"Error al actualizar: {str(e)}")
                    return -1, ""
            else:
                # Crear nueva receta
                print(f"Creando nueva receta: {receta_data['nombre']}")
                receta_id = self.receta_repository.create(receta_data)
                if receta_id <= 0:
                    QMessageBox.warning(self, "Error", f"No se pudo crear la receta: {receta_data['nombre']}")
                    return -1, ""
                print(f"Nueva receta creada con ID: {receta_id}")
                return receta_id, f"Postre '{receta_data['nombre']}' guardado correctamente."
        except Exception as e:
            import traceback
            print(f"Error en _guardar_receta: {str(e)}")
            print(traceback.format_exc())
            QMessageBox.critical(self, "Error en guardado", f"Error al guardar la receta: {str(e)}")
            return -1, ""
    
    def _guardar_ingredientes(self, receta_id):
        """Guarda los ingredientes de una receta"""
        print(f"Guardando ingredientes para receta ID: {receta_id}")
        for row in range(self.tabla_ingredientes.rowCount()):
            try:
                ingrediente_nombre = self.tabla_ingredientes.item(row, 0).text()
                cantidad = float(self.tabla_ingredientes.item(row, 1).text() or "0")
                
                print(f"Procesando ingrediente: {ingrediente_nombre}, cantidad: {cantidad}")
                
                # Buscar o crear insumo
                insumo = self.insumo_repository.get_by_name(ingrediente_nombre)
                
                if insumo:
                    insumo_id = insumo['id']
                    print(f"Insumo encontrado con ID: {insumo_id}")
                else:
                    # Crear un nuevo insumo si no existe
                    insumo_id = self._crear_nuevo_insumo(row)
                    print(f"Nuevo insumo creado con ID: {insumo_id}")
                    if insumo_id <= 0:
                        print(f"Error al crear insumo para: {ingrediente_nombre}")
                        continue
                
                # Agregar ingrediente a la receta
                resultado = self.ingrediente_repository.add_ingrediente(receta_id, insumo_id, cantidad)
                print(f"Ingrediente agregado con resultado: {resultado}")
                
            except Exception as e:
                import traceback
                print(f"Error al guardar ingrediente {row+1}: {str(e)}")
                print(traceback.format_exc())
    
    def _crear_nuevo_insumo(self, row):
        """Crea un nuevo insumo a partir de los datos de la fila de la tabla"""
        try:
            nombre = self.tabla_ingredientes.item(row, 0).text()
            unidad = self.tabla_ingredientes.item(row, 2).text()
            precio_unitario = extraer_numero(self.tabla_ingredientes.item(row, 3).text())
            
            nuevo_insumo = {
                'nombre': nombre,
                'contenido_neto': 1.0,  # Valor predeterminado
                'unidad': unidad,
                'precio': precio_unitario  # Precio unitario como precio total
            }
            return self.insumo_repository.create(nuevo_insumo)
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Error de integridad", 
                              "El nombre del insumo ya existe en la base de datos.")
        except sqlite3.OperationalError as e:
            QMessageBox.critical(self, "Error de base de datos", 
                               f"Error de operación en la base de datos: {str(e)}")
        except ValueError as e:
            QMessageBox.warning(self, "Error de valor", 
                              f"Valor numérico incorrecto: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Error inesperado", 
                               f"Ha ocurrido un error inesperado al crear insumo: {str(e)}")
        return -1
    
    def eliminar_receta(self):
        """Elimina la receta seleccionada de la base de datos"""
        receta_seleccionada = self.editor_receta.currentText()
        
        if receta_seleccionada == "Nueva receta...":
            QMessageBox.warning(self, "Eliminar receta", "Por favor, seleccione una receta existente para eliminar.")
            return
        
        # Confirmar eliminación
        confirmacion = QMessageBox.question(
            self, "Confirmar eliminación", 
            f"¿Está seguro de que desea eliminar la receta '{receta_seleccionada}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirmacion == QMessageBox.Yes:
            try:
                # Obtener ID de la receta
                receta_data = self.receta_repository.get_by_name(receta_seleccionada)
                if not receta_data:
                    QMessageBox.warning(self, "Error", "No se encontró la receta seleccionada.")
                    return
                
                # Eliminar la receta
                if self.receta_repository.delete(receta_data['id']):
                    QMessageBox.information(self, "Eliminar receta", 
                                          f"Receta '{receta_seleccionada}' eliminada correctamente.")
                    
                    # Limpiar estado y formulario
                    self.receta_actual = None
                    self._limpiar_formulario()
                    self.cargar_recetas_guardadas()
                else:
                    QMessageBox.warning(self, "Error", "No se pudo eliminar la receta.")
            except Exception as e:
                self._mostrar_error("Error al eliminar la receta", e)
    
    #############################################################
    # GESTIÓN DE INGREDIENTES
    #############################################################
    
    def agregar_ingrediente(self):
        """Muestra un diálogo para seleccionar un ingrediente de la lista de insumos"""
        try:
            # Obtener todos los insumos disponibles
            insumos = self.insumo_repository.get_all()
            
            # Filtrar insumos válidos
            insumos_validos = [i for i in insumos if i.get('nombre') and 
                              i.get('contenido_neto', 0) > 0 and 
                              i.get('precio', 0) > 0]
            
            if not insumos_validos:
                QMessageBox.warning(self, "Agregar ingrediente", 
                                 "No hay insumos válidos disponibles.\n"
                                 "Por favor, agregue o corrija insumos en la pestaña 'Tabla de Precios'.")
                return
            
            # Mostrar diálogo de selección
            insumo_seleccionado = self._mostrar_dialogo_seleccion(insumos_validos)
            if not insumo_seleccionado:
                return
                
            # Solicitar cantidad
            cantidad = self._solicitar_cantidad(insumo_seleccionado)
            if cantidad <= 0:
                return
            
            # Agregar a la tabla
            self._agregar_ingrediente_a_tabla(insumo_seleccionado, cantidad)
            
        except Exception as e:
            self._mostrar_error("Error al agregar ingrediente", e)
    
    def _mostrar_dialogo_seleccion(self, insumos_validos):
        """Muestra un diálogo para seleccionar un insumo y devuelve el seleccionado o None"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Seleccionar Ingrediente")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        # Lista de ingredientes disponibles
        ingredientes_list = QListWidget()
        for insumo in insumos_validos:
            descripcion = f"{insumo['nombre']} ({insumo['contenido_neto']} {insumo['unidad']}) - {format_precio(insumo['precio'])}"
            ingredientes_list.addItem(descripcion)
        
        layout.addWidget(QLabel("Seleccione un ingrediente:"))
        layout.addWidget(ingredientes_list)
        
        # Botones
        btn_layout = QHBoxLayout()
        btn_aceptar = QPushButton("Aceptar")
        btn_cancelar = QPushButton("Cancelar")
        btn_layout.addWidget(btn_aceptar)
        btn_layout.addWidget(btn_cancelar)
        layout.addLayout(btn_layout)
        
        dialog.setLayout(layout)
        
        # Conectar botones
        btn_cancelar.clicked.connect(dialog.reject)
        btn_aceptar.clicked.connect(dialog.accept)
        
        if dialog.exec_() == QDialog.Accepted and ingredientes_list.currentRow() >= 0:
            return insumos_validos[ingredientes_list.currentRow()]
        return None
    
    def _solicitar_cantidad(self, insumo):
        """Solicita la cantidad del insumo y la devuelve, o 0 si se canceló"""
        cantidad, ok = QInputDialog.getDouble(
            self, "Cantidad", 
            f"Ingrese la cantidad de {insumo['nombre']} ({insumo['unidad']}):",
            1, 0, insumo['contenido_neto'] * 10, 2
        )
        return cantidad if ok else 0
    
    def _agregar_ingrediente_a_tabla(self, insumo, cantidad):
        """Agrega un ingrediente a la tabla con la cantidad especificada"""
        # Calcular precio unitario y costo, considerando el rendimiento
        rendimiento = insumo.get('rendimiento', 100.0) / 100.0  # Convertir de porcentaje a factor
        
        # El precio unitario es el precio dividido por el contenido neto, ajustado por rendimiento
        precio_unitario = insumo['precio'] / (insumo['contenido_neto'] * rendimiento)
        costo = cantidad * precio_unitario
        
        # Agregar a la tabla de ingredientes
        row_position = self.tabla_ingredientes.rowCount()
        self.tabla_ingredientes.insertRow(row_position)
        self.tabla_ingredientes.setItem(row_position, 0, QTableWidgetItem(insumo['nombre']))
        self.tabla_ingredientes.setItem(row_position, 1, QTableWidgetItem(str(cantidad)))
        self.tabla_ingredientes.setItem(row_position, 2, QTableWidgetItem(insumo['unidad']))
        self.tabla_ingredientes.setItem(row_position, 3, QTableWidgetItem(format_precio(precio_unitario)))
        self.tabla_ingredientes.setItem(row_position, 4, QTableWidgetItem(format_precio(costo)))
        # El porcentaje se calculará cuando se llame a calcular_costos_receta()
        
        # Recalcular costos
        self.calcular_costos_receta()
    
    def eliminar_ingrediente(self):
        """Elimina el ingrediente seleccionado de la tabla"""
        current_row = self.tabla_ingredientes.currentRow()
        if current_row >= 0:
            self.tabla_ingredientes.removeRow(current_row)
            self.calcular_costos_receta()
        else:
            QMessageBox.warning(self, "Eliminar ingrediente", 
                               "Por favor, seleccione un ingrediente para eliminar.")
    
    #############################################################
    # CÁLCULOS
    #############################################################
    
    def calcular_costos_receta(self):
        """Calcula los costos totales de la receta y por porción"""
        try:
            # Calcular costo total
            costo_total = sum(extraer_numero(self.tabla_ingredientes.item(row, 4).text()) 
                             for row in range(self.tabla_ingredientes.rowCount()))
            
            # Actualizar los costos totales
            porciones = self.receta_porciones.value()
            costo_porcion = costo_total / porciones if porciones > 0 else 0
            
            # Actualizar etiquetas
            self.costo_total.setText(format_precio(costo_total))
            self.costo_porcion.setText(format_precio(costo_porcion))
            
            # Actualizar porcentajes del costo total
            self._actualizar_porcentajes(costo_total)
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error al calcular costos: {str(e)}")
    
    def _actualizar_porcentajes(self, costo_total):
        """Actualiza los porcentajes en la tabla de ingredientes"""
        if costo_total > 0:
            for row in range(self.tabla_ingredientes.rowCount()):
                costo_ing = extraer_numero(self.tabla_ingredientes.item(row, 4).text())
                porcentaje = (costo_ing / costo_total) * 100
                # Solo añadir porcentaje si existe la columna 5
                if self.tabla_ingredientes.columnCount() > 5:
                    self.tabla_ingredientes.setItem(row, 5, QTableWidgetItem(f"{porcentaje:.1f}%"))
    
    #############################################################
    # UTILIDADES
    #############################################################
    
    def on_row_selection(self):
        """Resalta la fila seleccionada en la tabla"""
        for row in range(self.tabla_ingredientes.rowCount()):
            for col in range(self.tabla_ingredientes.columnCount()):
                item = self.tabla_ingredientes.item(row, col)
                if item:
                    if row == self.tabla_ingredientes.currentRow():
                        item.setBackground(QColor(220, 230, 255))  # Azul claro
                    else:
                        item.setBackground(QColor(255, 255, 255))  # Blanco
    
    def _mostrar_error(self, titulo, error):
        """Muestra un mensaje de error"""
        QMessageBox.critical(self, titulo, f"{titulo}: {str(error)}")
    
    def _crear_tabla_ingredientes(self):
        """Crea la tabla para mostrar los ingredientes de la receta"""
        tabla = QTableWidget()
        tabla.setColumnCount(5)  # 5 columnas: Ingrediente, Cantidad, Unidad, Precio Unit., Subtotal
        tabla.setHorizontalHeaderLabels([
            "Ingrediente", "Cantidad", "Unidad", 
            "Precio Unit.", "Subtotal"
        ])
        
        # Configurar anchura de columnas
        tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        tabla.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        tabla.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        tabla.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        
        return tabla