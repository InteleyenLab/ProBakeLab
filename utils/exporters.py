import pandas as pd
from datetime import datetime
import os
from typing import List, Dict, Any, Tuple, Optional

from config import EXPORT_DIR
from utils.logging_config import get_logger

logger = get_logger('exporters')

class ExcelExporter:
    """
    Clase para exportar datos de la aplicación a archivos Excel.
    Proporciona métodos para diversos tipos de datos como costos de producción,
    recetas e insumos.
    """
    
    @staticmethod
    def _generar_nombre_archivo(prefijo: str, nombre_base: str = "") -> str:
        """
        Genera un nombre de archivo con timestamp.
        
        Args:
            prefijo: Prefijo para el nombre del archivo
            nombre_base: Nombre base que se incluirá en el archivo
            
        Returns:
            str: Ruta completa del archivo
        """
        from config import EXPORT_DIR
        os.makedirs(EXPORT_DIR, exist_ok=True)
        
        fecha_actual = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_sanitizado = nombre_base.replace(" ", "_").lower()
        nombre_archivo = f"{prefijo}_{nombre_sanitizado}_{fecha_actual}.xlsx"
        return os.path.join(EXPORT_DIR, nombre_archivo)
    
    @staticmethod
    def _exportar_dataframes(ruta_archivo: str, hojas: Dict[str, pd.DataFrame]) -> str:
        """
        Método genérico para exportar múltiples DataFrames a un archivo Excel.
        
        Args:
            ruta_archivo: Ruta completa donde se guardará el archivo
            hojas: Diccionario con nombres de hojas y sus DataFrames
            
        Returns:
            str: Ruta del archivo generado
        """
        try:
            with pd.ExcelWriter(ruta_archivo) as writer:
                for nombre_hoja, df in hojas.items():
                    df.to_excel(writer, sheet_name=nombre_hoja, index=False)
            
            logger.info(f"Datos exportados correctamente a: {ruta_archivo}")
            return ruta_archivo
        except Exception as e:
            logger.error(f"Error al exportar a Excel: {e}")
            raise
    
    @staticmethod
    def exportar_costos_produccion(
            datos_costos: List[List[str]], 
            info_general: List[List[str]], 
            desglose_costos: List[List[str]], 
            receta_nombre: str = "receta"
        ) -> str:
        """
        Exporta los datos de costos de producción a un archivo Excel.
        
        Args:
            datos_costos: Lista de pares [concepto, valor] con los costos
            info_general: Lista de pares [parámetro, valor] con información general
            desglose_costos: Lista de pares [concepto, valor] con el desglose de costos por minuto
            receta_nombre: Nombre de la receta para incluir en el nombre del archivo
            
        Returns:
            str: Ruta del archivo Excel generado
        """
        try:
            # Crear DataFrames
            df_costos = pd.DataFrame(datos_costos, columns=["Concepto", "Valor"])
            df_info = pd.DataFrame(info_general, columns=["Parámetro", "Valor"])
            df_desglose = pd.DataFrame(desglose_costos, columns=["Concepto", "Valor"])
            
            # Generar nombre y ruta del archivo
            ruta_completa = ExcelExporter._generar_nombre_archivo("costos", receta_nombre)
            
            # Exportar a Excel usando método común
            hojas = {
                "Información General": df_info,
                "Desglose de Costos": df_costos,
                "Costos por Minuto": df_desglose
            }
            
            return ExcelExporter._exportar_dataframes(ruta_completa, hojas)
            
        except Exception as e:
            logger.error(f"Error al exportar costos a Excel: {e}")
            raise
    
    @staticmethod
    def exportar_receta(
            datos_receta: Dict[str, Any], 
            ingredientes: List[Dict[str, Any]]
        ) -> str:
        """
        Exporta los datos de una receta completa a un archivo Excel.
        
        Args:
            datos_receta: Diccionario con los datos de la receta
            ingredientes: Lista de diccionarios con los ingredientes
            
        Returns:
            str: Ruta del archivo Excel generado
        """
        try:
            # Crear DataFrame de información de la receta
            info_receta = [[k, v] for k, v in datos_receta.items()]
            df_info = pd.DataFrame(info_receta, columns=["Propiedad", "Valor"])
            
            # Crear DataFrame de ingredientes
            df_ingredientes = pd.DataFrame(ingredientes)
            
            # Generar nombre y ruta del archivo
            nombre_receta = datos_receta.get("nombre", "receta")
            ruta_completa = ExcelExporter._generar_nombre_archivo("receta", nombre_receta)
            
            # Exportar a Excel usando método común
            hojas = {
                "Información de la Receta": df_info,
                "Ingredientes": df_ingredientes
            }
            
            return ExcelExporter._exportar_dataframes(ruta_completa, hojas)
            
        except Exception as e:
            logger.error(f"Error al exportar receta a Excel: {e}")
            raise
    
    @staticmethod
    def exportar_insumos(insumos: List[Dict[str, Any]]) -> str:
        """
        Exporta la lista de insumos a un archivo Excel.
        
        Args:
            insumos: Lista de diccionarios con los datos de los insumos
            
        Returns:
            str: Ruta del archivo Excel generado
        """
        try:
            # Crear DataFrame de insumos
            df_insumos = pd.DataFrame(insumos)
            
            # Generar nombre y ruta del archivo
            ruta_completa = ExcelExporter._generar_nombre_archivo("insumos")
            
            # Exportar a Excel usando método común
            hojas = {"Insumos": df_insumos}
            
            return ExcelExporter._exportar_dataframes(ruta_completa, hojas)
            
        except Exception as e:
            logger.error(f"Error al exportar insumos a Excel: {e}")
            raise
    
    @staticmethod
    def verificar_requisitos() -> Tuple[bool, str]:
        """
        Verifica que los requisitos para la exportación estén instalados.
        
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            import pandas
            # Verificamos si pandas puede usar Excel sin importar openpyxl directamente
            writer_engine = pandas.io.excel._base.ExcelWriter
            if writer_engine is not None:
                return True, "Requisitos disponibles"
            else:
                return False, "Pandas no tiene soporte para Excel"
        except ImportError as e:
            return False, f"Faltan requisitos para la exportación: {str(e)}\nInstale los paquetes con: pip install pandas openpyxl"
        except AttributeError as e:
            # Si no encuentra la clase ExcelWriter en pandas
            return False, "Pandas no tiene la configuración correcta para Excel. Instale openpyxl con: pip install openpyxl"


class PDFExporter:
    """
    Clase para exportar datos de la aplicación a archivos PDF.
    Proporciona métodos para exportar diferentes tipos de contenido como
    costos de producción, recetas, etc.
    """
    
    @staticmethod
    def _generar_nombre_archivo(prefijo: str, nombre_base: str = "") -> str:
        """
        Genera un nombre de archivo con timestamp.
        
        Args:
            prefijo: Prefijo para el nombre del archivo
            nombre_base: Nombre base que se incluirá en el archivo
            
        Returns:
            str: Ruta completa del archivo
        """
        fecha_actual = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_sanitizado = nombre_base.replace(" ", "_").lower()
        nombre_archivo = f"{prefijo}_{nombre_sanitizado}_{fecha_actual}.pdf"
        return os.path.join(EXPORT_DIR, nombre_archivo)
    
    @staticmethod
    def verificar_requisitos() -> Tuple[bool, str]:
        """
        Verifica que los requisitos para la exportación a PDF estén instalados.
        
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            # Intentamos importar reportlab y sus módulos necesarios
            import reportlab
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib import colors
            return True, "Requisitos disponibles"
        except ImportError as e:
            return False, f"Faltan requisitos para la exportación a PDF: {str(e)}\nInstale el paquete con: pip install reportlab"
    
    @staticmethod
    def exportar_costos_produccion(
            datos_costos: List[List[str]], 
            info_general: List[List[str]], 
            desglose_costos: List[List[str]], 
            receta_nombre: str = "receta"
        ) -> str:
        """
        Exporta los datos de costos de producción a un archivo PDF.
        
        Args:
            datos_costos: Lista de pares [concepto, valor] con los costos
            info_general: Lista de pares [parámetro, valor] con información general
            desglose_costos: Lista de pares [concepto, valor] con el desglose de costos por minuto
            receta_nombre: Nombre de la receta para incluir en el nombre del archivo
            
        Returns:
            str: Ruta del archivo PDF generado
        """
        # Verificamos que reportlab esté disponible
        disponible, mensaje = PDFExporter.verificar_requisitos()
        if not disponible:
            logger.error(f"No se pudo generar PDF: {mensaje}")
            raise ImportError(mensaje)
            
        try:
            # Importamos aquí ya que sabemos que está disponible
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            
            # Generar nombre y ruta del archivo
            ruta_completa = PDFExporter._generar_nombre_archivo("costos", receta_nombre)
            
            # Crear documento PDF
            doc = SimpleDocTemplate(
                ruta_completa,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=30,
                bottomMargin=30
            )
            
            elements = []
            styles = getSampleStyleSheet()
            titulo_style = styles['Heading1']
            subtitulo_style = styles['Heading2']
            texto_style = styles['Normal']
            
            # Título del documento
            elements.append(Paragraph(f"Costos de Producción - {receta_nombre}", titulo_style))
            elements.append(Spacer(1, 20))
            
            # Información general
            elements.append(Paragraph("Información General", subtitulo_style))
            elements.append(Spacer(1, 10))
            
            tabla_info = Table(info_general, colWidths=[200, 300])
            tabla_info.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
            ]))
            elements.append(tabla_info)
            elements.append(Spacer(1, 20))
            
            # Desglose de costos
            elements.append(Paragraph("Desglose de Costos", subtitulo_style))
            elements.append(Spacer(1, 10))
            
            tabla_costos = Table(datos_costos, colWidths=[300, 200])
            tabla_costos.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
            ]))
            elements.append(tabla_costos)
            elements.append(Spacer(1, 20))
            
            # Costos por minuto
            elements.append(Paragraph("Costos por Minuto", subtitulo_style))
            elements.append(Spacer(1, 10))
            
            tabla_desglose = Table(desglose_costos, colWidths=[300, 200])
            tabla_desglose.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
            ]))
            elements.append(tabla_desglose)
            
            # Nota al pie
            elements.append(Spacer(1, 30))
            fecha_generado = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            elements.append(Paragraph(f"Documento generado el {fecha_generado}", texto_style))
            
            # Generar PDF
            doc.build(elements)
            
            logger.info(f"Datos exportados correctamente a PDF: {ruta_completa}")
            return ruta_completa
            
        except Exception as e:
            logger.error(f"Error al exportar costos a PDF: {e}")
            raise


def exportar_a_excel(datos: Dict[str, pd.DataFrame], nombre_archivo: Optional[str] = None) -> str:
    """
    Función genérica para exportar cualquier conjunto de datos a Excel.
    
    Args:
        datos: Diccionario donde las claves son nombres de hojas y los valores son DataFrames
        nombre_archivo: Nombre personalizado para el archivo (opcional)
        
    Returns:
        str: Ruta del archivo Excel generado
    """
    try:
        if nombre_archivo is None:
            ruta_completa = ExcelExporter._generar_nombre_archivo("exportacion")
        else:
            ruta_completa = os.path.join(EXPORT_DIR, nombre_archivo)
        
        return ExcelExporter._exportar_dataframes(ruta_completa, datos)
        
    except Exception as e:
        logger.error(f"Error en exportación genérica: {e}")
        raise