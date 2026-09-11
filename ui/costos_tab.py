from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
                           QGroupBox, QFormLayout, QTableWidget, QTableWidgetItem, 
                           QPushButton, QHeaderView, QDoubleSpinBox, QSpinBox, 
                           QMessageBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
import logging

from data.database import DatabaseManager
from data.repository import RecetaRepository
from utils.formatters import format_precio, extraer_numero
from utils.exporters import ExcelExporter, PDFExporter
from config import DEFAULT_MONTHLY_SALARY, DEFAULT_MONTHLY_SERVICES
from config import DEFAULT_WORKDAYS_PER_MONTH, DEFAULT_INDIRECT_COSTS

logger = logging.getLogger('costos_tab')

class CostosTab(QWidget):
    """
    Pestaña para el cálculo de costos de producción y precios de venta.
    Permite seleccionar una receta y calcular los costos asociados con su producción,
    incluyendo ingredientes, mano de obra, servicios y otros costos indirectos.
    """
    
    def __init__(self, db_manager=None):
        """Inicializa la pestaña de costos de producción."""        
        super().__init__()
        self.db_manager = db_manager or DatabaseManager()
        self.receta_repository = RecetaRepository(self.db_manager)
        
        self.setup_ui()
        self.cargar_recetas_guardadas()
        
        # Calcular costos automáticamente para la primera receta si existe
        if self.selector_receta.count() > 1:
            self.selector_receta.setCurrentIndex(1)
            QTimer.singleShot(100, self.calcular_costos_produccion)
    
    def setup_ui(self):
        """Configura la interfaz de usuario principal."""        
        layout = QVBoxLayout()
        
        # Encabezado y selector de receta
        layout.addWidget(self._crear_titulo("Costos de Producción"))
        layout.addLayout(self._crear_selector_receta())
        
        # Dividir la pestaña en dos columnas
        columnas = QHBoxLayout()
        columnas.addLayout(self._crear_columna_izquierda(), 60)
        columnas.addLayout(self._crear_columna_derecha(), 40)
        
        layout.addLayout(columnas)
        self.setLayout(layout)
    
    def _crear_titulo(self, texto):
        """Crea un título con el formato establecido."""        
        titulo = QLabel(texto)
        titulo.setFont(QFont("Arial", 14, QFont.Bold))
        return titulo
    
    def _crear_selector_receta(self):
        """Crea el selector de recetas."""        
        layout = QHBoxLayout()
        layout.addWidget(QLabel("Seleccionar receta:"))
        self.selector_receta = QComboBox()
        self.selector_receta.addItems(["Seleccione una receta..."])
        layout.addWidget(self.selector_receta)
        return layout
    
    def _crear_columna_izquierda(self):
        """Crea la columna izquierda con parámetros y tabla de costos."""        
        layout = QVBoxLayout()
        layout.addWidget(self._crear_grupo_parametros())
        layout.addWidget(self._crear_tabla_costos())
        return layout
    
    def _crear_columna_derecha(self):
        """Crea la columna derecha con precio sugerido e información de receta."""        
        layout = QVBoxLayout()
        layout.addWidget(self._crear_grupo_precio())
        layout.addWidget(self._crear_grupo_info_receta())
        layout.addLayout(self._crear_botones())
        layout.addStretch()
        return layout
    
    def _crear_grupo_parametros(self):
        """Crea el grupo de parámetros de producción."""        
        grupo = QGroupBox("Parámetros de Producción")
        form = QFormLayout()
        
        # Sueldo mensual
        self.sueldo_mensual = QDoubleSpinBox()
        self.sueldo_mensual.setRange(0, 10000000)
        self.sueldo_mensual.setValue(DEFAULT_MONTHLY_SALARY)
        self.sueldo_mensual.setSingleStep(50000)
        form.addRow("Sueldo mensual ($):", self.sueldo_mensual)
        
        # Días laborables
        self.dias_laborables = QSpinBox()
        self.dias_laborables.setRange(1, 31)
        self.dias_laborables.setValue(DEFAULT_WORKDAYS_PER_MONTH)
        form.addRow("Días laborables al mes:", self.dias_laborables)
        
        # Costos de servicios
        self.costo_servicios = QDoubleSpinBox()
        self.costo_servicios.setRange(0, 5000000)
        self.costo_servicios.setValue(DEFAULT_MONTHLY_SERVICES)
        self.costo_servicios.setSingleStep(10000)
        form.addRow("Costos servicios mensuales ($):", self.costo_servicios)
        
        # Costos indirectos
        self.costo_indirecto = QDoubleSpinBox()
        self.costo_indirecto.setRange(0, 1000000)
        self.costo_indirecto.setValue(DEFAULT_INDIRECT_COSTS)
        form.addRow("Otros costos indirectos ($):", self.costo_indirecto)
        
        # Factor de rendimiento
        self.factor_rendimiento = QDoubleSpinBox()
        self.factor_rendimiento.setRange(0.1, 2.0)
        self.factor_rendimiento.setValue(1.0)
        self.factor_rendimiento.setSingleStep(0.1)
        form.addRow("Factor de rendimiento:", self.factor_rendimiento)
        
        # Margen de utilidad
        self.margen_utilidad = QDoubleSpinBox()
        self.margen_utilidad.setRange(0, 100)
        self.margen_utilidad.setValue(30)
        self.margen_utilidad.setSuffix("%")
        form.addRow("Margen de utilidad:", self.margen_utilidad)
        
        grupo.setLayout(form)
        return grupo
    
    def _crear_tabla_costos(self):
        """Crea la tabla para mostrar el desglose de costos."""
        grupo = QGroupBox("Desglose de Costos")
        layout = QVBoxLayout()
        
        self.tabla_costos = QTableWidget()
        self.tabla_costos.setColumnCount(2)
        self.tabla_costos.setHorizontalHeaderLabels(["Concepto", "Valor ($)"])
        self.tabla_costos.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        
        # Conceptos a mostrar - Eliminado "Costo de ingredientes (por unidad)"
        conceptos = [
            "Costo de ingredientes (total)",
            "Costo de mano de obra (por unidad)",
            "Costo de servicios (por unidad)",
            "Otros costos indirectos (por unidad)",
            "Costo total por unidad",
            "Margen de utilidad"
        ]
        
        self.tabla_costos.setRowCount(len(conceptos))
        for i, concepto in enumerate(conceptos):
            self.tabla_costos.setItem(i, 0, QTableWidgetItem(concepto))
            self.tabla_costos.setItem(i, 1, QTableWidgetItem(format_precio(0.00)))
        
        layout.addWidget(self.tabla_costos)
        grupo.setLayout(layout)
        return grupo
    
    def _crear_grupo_precio(self):
        """Crea el grupo que muestra el precio de venta sugerido."""
        grupo = QGroupBox("PRECIO DE VENTA SUGERIDO")
        grupo.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                color: #004d99;
                border: 2px solid #004d99;
                border-radius: 5px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        
        layout = QVBoxLayout()
        
        # Etiqueta para el precio
        self.precio_venta_label = QLabel(format_precio(0.00))
        self.precio_venta_label.setAlignment(Qt.AlignCenter)
        self.precio_venta_label.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            color: #004d99;
            margin: 10px;
            padding: 20px;
            background-color: #f0f8ff;
            border-radius: 5px;
        """)
        layout.addWidget(self.precio_venta_label)
        
        # Información adicional
        self.precio_info = QLabel(
            "Este es el precio recomendado por unidad\n"
            "para alcanzar el margen de utilidad establecido."
        )
        self.precio_info.setAlignment(Qt.AlignCenter)
        self.precio_info.setStyleSheet("color: #666; margin-bottom: 10px;")
        layout.addWidget(self.precio_info)
        
        grupo.setLayout(layout)
        return grupo
    
    def _crear_grupo_info_receta(self):
        """Crea el grupo con información de la receta seleccionada."""
        grupo = QGroupBox("Información de la Receta")
        form = QFormLayout()
        
        self.receta_info_nombre = QLabel("-")
        self.receta_info_categoria = QLabel("-")
        self.receta_info_porciones = QLabel("-")
        self.receta_info_costo_base = QLabel(format_precio(0.00))
        
        form.addRow("Nombre:", self.receta_info_nombre)
        form.addRow("Categoría:", self.receta_info_categoria)
        form.addRow("Porciones por receta:", self.receta_info_porciones)
        form.addRow("Costo por porción base:", self.receta_info_costo_base)
        
        grupo.setLayout(form)
        return grupo
    
    def _crear_botones(self):
        """Crea los botones de acción."""
        layout = QVBoxLayout()
        
        # Botón de calcular
        btn_calcular = QPushButton("Calcular Costos de Producción")
        btn_calcular.setStyleSheet("""
            QPushButton {
                background-color: #004d99;
                color: white;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #006699;
            }
        """)
        btn_calcular.clicked.connect(self.calcular_costos_produccion)
        layout.addWidget(btn_calcular)
        
        # Layout horizontal para botones de exportación
        export_layout = QHBoxLayout()
        
        # Botón de exportar a Excel
        btn_exportar_excel = QPushButton("Exportar a Excel")
        btn_exportar_excel.clicked.connect(self.exportar_costos_excel)
        export_layout.addWidget(btn_exportar_excel)
        
        # Botón de exportar a PDF
        btn_exportar_pdf = QPushButton("Exportar a PDF")
        btn_exportar_pdf.setStyleSheet("""
            QPushButton {
                background-color: #993300;
                color: white;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #cc4400;
            }
        """)
        btn_exportar_pdf.clicked.connect(self.exportar_costos_pdf)
        export_layout.addWidget(btn_exportar_pdf)
        
        layout.addLayout(export_layout)
        
        return layout
    
    def cargar_recetas_guardadas(self):
        """Carga las recetas disponibles en el selector."""
        try:
            texto_actual = self.selector_receta.currentText()
            
            # Reiniciar el combobox
            self.selector_receta.clear()
            self.selector_receta.addItem("Seleccione una receta...")
            
            # Cargar recetas
            recetas = self.receta_repository.get_all()
            if recetas:
                for receta in recetas:
                    self.selector_receta.addItem(receta['nombre'])
            
            # Restaurar selección previa
            idx = self.selector_receta.findText(texto_actual)
            if idx >= 0:
                self.selector_receta.setCurrentIndex(idx)
            elif self.selector_receta.count() > 1:
                self.selector_receta.setCurrentIndex(1)
                
            logger.debug(f"Recetas cargadas: {self.selector_receta.count()-1}")
        except Exception as e:
            logger.error(f"Error al cargar recetas: {e}")
            QMessageBox.critical(self, "Error", f"Error al cargar recetas: {str(e)}")
    
    def calcular_costos_produccion(self):
        """Calcula los costos de producción para la receta seleccionada."""
        # Verificar selección
        receta_seleccionada = self.selector_receta.currentText()
        if receta_seleccionada == "Seleccione una receta..." or self.selector_receta.currentIndex() == 0:
            QMessageBox.warning(self, "Calcular costos", "Por favor, seleccione una receta.")
            return
        
        try:
            # Obtener receta
            receta_data = self._obtener_datos_receta(receta_seleccionada)
            if not receta_data:
                return
            
            # Calcular costos
            costos = self._calcular_costos(receta_data)
            
            # Actualizar UI
            self._actualizar_interfaz(costos)
            
        except Exception as e:
            logger.error(f"Error en cálculo de costos: {e}")
            QMessageBox.critical(self, "Error de cálculo", 
                               f"Ocurrió un error al calcular los costos:\n{str(e)}")
                    
    def _obtener_datos_receta(self, nombre_receta):
        """Obtiene los datos completos de una receta."""
        try:
            receta = self.receta_repository.get_by_name(nombre_receta)
            if not receta:
                QMessageBox.warning(self, "Error", f"No se encontró la receta: {nombre_receta}")
                return None
            
            # Complementar información
            receta['ingredientes'] = self.receta_repository.get_ingredient_details(receta['id'])
            receta['costo_total'] = self.receta_repository.get_costo_total(receta['id'])
            
            return receta
        except Exception as e:
            logger.error(f"Error al obtener datos de receta '{nombre_receta}': {e}")
            raise
    
    def _calcular_costos(self, receta_data):
        """Calcula los costos de producción con los parámetros actuales."""
        # Parámetros de cálculo
        sueldo = self.sueldo_mensual.value()
        servicios = self.costo_servicios.value()
        dias = self.dias_laborables.value()
        costos_indirectos = self.costo_indirecto.value()
        margen = self.margen_utilidad.value() / 100
        factor_rendimiento = self.factor_rendimiento.value()
        
        # Datos de receta
        costo_total = receta_data['costo_total']
        porciones = receta_data['porciones']
        tiempo_prep = receta_data.get('tiempo_preparacion', 30)
        tiempo_coccion = receta_data.get('tiempo_coccion', 45)
        tiempo_total = tiempo_prep + tiempo_coccion
        
        # Porciones ajustadas por factor de rendimiento
        porciones_ajustadas = porciones * factor_rendimiento
        
        # Costo por porción
        costo_ing_porcion = costo_total / porciones_ajustadas if porciones_ajustadas > 0 else 0
        
        # Costos de mano de obra y servicios - Ahora basados solo en días
        minutos_laborables = dias * 24 * 60  # Usamos 24 horas por día como referencia completa
        if minutos_laborables > 0:
            costo_minuto_mo = sueldo / minutos_laborables
            costo_minuto_serv = servicios / minutos_laborables
            
            # Costos por receta completa (no por porción)
            costo_mo_receta = costo_minuto_mo * tiempo_total
            costo_serv_receta = costo_minuto_serv * tiempo_total
            
            # Costo por unidad (solo los indirectos se mantienen por unidad)
            costo_mo_unidad = costo_mo_receta  # Ya no se divide por las porciones
            costo_serv_unidad = costo_serv_receta  # Ya no se divide por las porciones
        else:
            costo_mo_unidad = 0
            costo_serv_unidad = 0
        
        # Costo total por unidad (receta completa)
        costo_total_unidad = (
            costo_total + 
            costo_mo_unidad +
            costo_serv_unidad +
            costos_indirectos
        )
        
        # Precio de venta y margen
        if margen < 1:
            precio_venta = costo_total_unidad / (1 - margen)
        else:
            # Margen como markup si es >= 100%
            precio_venta = costo_total_unidad * 2
        
        valor_margen = precio_venta - costo_total_unidad
        
        return {
            'costo_ingredientes_total': costo_total,
            'costo_ingredientes_unidad': costo_ing_porcion * porciones_ajustadas,  # Ahora multiplicamos por las porciones para tener el costo total
            'costo_mano_obra': costo_mo_unidad,
            'costo_servicios_unidad': costo_serv_unidad,
            'costos_indirectos': costos_indirectos,
            'costo_total_unidad': costo_total_unidad,
            'valor_margen': valor_margen,
            'precio_venta': precio_venta,
            'receta': receta_data,
            'porciones_ajustadas': porciones_ajustadas
        }
    
    def _actualizar_interfaz(self, costos):
        """Actualiza la interfaz con los resultados calculados."""
        # Actualizar tabla de costos - Ajustado índices después de eliminar la fila
        self.tabla_costos.setItem(0, 1, QTableWidgetItem(format_precio(costos['costo_ingredientes_total'])))
        self.tabla_costos.setItem(1, 1, QTableWidgetItem(format_precio(costos['costo_mano_obra'])))
        self.tabla_costos.setItem(2, 1, QTableWidgetItem(format_precio(costos['costo_servicios_unidad'])))
        self.tabla_costos.setItem(3, 1, QTableWidgetItem(format_precio(costos['costos_indirectos'])))
        self.tabla_costos.setItem(4, 1, QTableWidgetItem(format_precio(costos['costo_total_unidad'])))
        self.tabla_costos.setItem(5, 1, QTableWidgetItem(format_precio(costos['valor_margen'])))
        
        # Actualizar precio sugerido
        self.precio_venta_label.setText(format_precio(costos['precio_venta']))
        
        # Actualizar información de la receta
        receta = costos['receta']
        self.receta_info_nombre.setText(receta['nombre'])
        self.receta_info_categoria.setText(receta['categoria'])
        porciones_text = f"{receta['porciones']} ({costos['porciones_ajustadas']:.1f} ajustado)"
        self.receta_info_porciones.setText(porciones_text)
        
        # Calcular y mostrar costo base por porción
        if receta['porciones'] > 0:
            costo_porcion = receta['costo_total'] / receta['porciones']
        else:
            costo_porcion = 0
        self.receta_info_costo_base.setText(format_precio(costo_porcion))
    
    def exportar_costos_excel(self):
        """Exporta los datos de costos a Excel."""
        # Verificar si hay datos para exportar
        if self.selector_receta.currentIndex() <= 0:
            QMessageBox.warning(self, "Exportar", 
                              "Debe seleccionar una receta y calcular los costos primero.")
            return
        
        try:
            # Recopilar datos de la tabla de costos
            datos_costos = []
            for fila in range(self.tabla_costos.rowCount()):
                concepto = self.tabla_costos.item(fila, 0).text()
                valor = self.tabla_costos.item(fila, 1).text()
                datos_costos.append([concepto, valor])
            
            # Datos generales
            info_general = [
                ["Receta", self.receta_info_nombre.text()],
                ["Categoría", self.receta_info_categoria.text()],
                ["Porciones", self.receta_info_porciones.text()],
                ["Precio de venta sugerido", self.precio_venta_label.text()]
            ]
            
            # Datos de costos por minuto
            costos_por_minuto = self._calcular_costos_por_minuto()
            
            # Exportar a Excel
            nombre_archivo = self.receta_info_nombre.text().replace(" ", "_").lower()
            ruta_archivo = ExcelExporter.exportar_costos_produccion(
                datos_costos, info_general, costos_por_minuto, nombre_archivo
            )
            
            QMessageBox.information(
                self, "Exportación exitosa", 
                f"Los datos han sido exportados exitosamente a:\n{ruta_archivo}"
            )
            
        except Exception as e:
            logger.error(f"Error al exportar costos a Excel: {e}")
            QMessageBox.critical(self, "Error", f"Error al exportar costos a Excel: {str(e)}")
    
    def exportar_costos_pdf(self):
        """Exporta los datos de costos a PDF."""
        # Verificar si hay datos para exportar
        if self.selector_receta.currentIndex() <= 0:
            QMessageBox.warning(self, "Exportar", 
                              "Debe seleccionar una receta y calcular los costos primero.")
            return
        
        try:
            # Verificar requisitos
            ok, mensaje = PDFExporter.verificar_requisitos()
            if not ok:
                QMessageBox.warning(self, "Faltan requisitos", mensaje)
                return
                
            # Recopilar datos de la tabla de costos
            datos_costos = []
            datos_costos.append(["Concepto", "Valor"])  # Encabezado
            for fila in range(self.tabla_costos.rowCount()):
                concepto = self.tabla_costos.item(fila, 0).text()
                valor = self.tabla_costos.item(fila, 1).text()
                datos_costos.append([concepto, valor])
            
            # Datos generales
            info_general = [
                ["Parámetro", "Valor"],  # Encabezado
                ["Receta", self.receta_info_nombre.text()],
                ["Categoría", self.receta_info_categoria.text()],
                ["Porciones", self.receta_info_porciones.text()],
                ["Precio de venta sugerido", self.precio_venta_label.text()]
            ]
            
            # Datos de costos por minuto
            costos_por_minuto = self._calcular_costos_por_minuto()
            
            # Exportar a PDF
            nombre_archivo = self.receta_info_nombre.text().replace(" ", "_").lower()
            ruta_archivo = PDFExporter.exportar_costos_produccion(
                datos_costos, info_general, costos_por_minuto, nombre_archivo
            )
            
            QMessageBox.information(
                self, "Exportación exitosa", 
                f"Los datos han sido exportados exitosamente a PDF:\n{ruta_archivo}"
            )
            
        except Exception as e:
            logger.error(f"Error al exportar costos a PDF: {e}")
            QMessageBox.critical(self, "Error", f"Error al exportar costos a PDF: {str(e)}")
    
    def exportar_costos(self):
        """Método obsoleto, se mantiene por retrocompatibilidad."""
        self.exportar_costos_excel()
        
    def _calcular_costos_por_minuto(self):
        """Calcula los costos por minuto para la exportación."""
        # Cálculo de minutos laborables - Ahora basados solo en días
        minutos = self.dias_laborables.value() * 24 * 60  # Día completo de referencia
        
        if minutos > 0:
            costo_mo = self.sueldo_mensual.value() / minutos
            costo_servicio = self.costo_servicios.value() / minutos
        else:
            costo_mo = 0
            costo_servicio = 0
        
        return [
            ["Concepto", "Valor por minuto ($)"],
            ["NOTA:", "Los costos de mano de obra y servicios se calculan para la receta completa."],
            ["Minutos laborables mensuales", str(minutos)],
            ["Costo de servicios", format_precio(costo_servicio)],
            ["Costo de mano de obra", format_precio(costo_mo)]
        ]