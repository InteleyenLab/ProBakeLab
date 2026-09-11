"""
Utilidades para aplicar estilos a los elementos de la interfaz gráfica.
"""

from PyQt5.QtGui import QColor, QPalette
from PyQt5.QtWidgets import QTableView, QTableWidget, QAbstractItemView


def aplicar_filas_alternadas(tabla, color_claro=None, color_oscuro=None):
    """
    Aplica un estilo de filas alternadas a una tabla (QTableView o QTableWidget).
    
    Args:
        tabla: La tabla a la que aplicar el estilo (QTableView o QTableWidget)
        color_claro: Color para las filas pares (por defecto blanco)
        color_oscuro: Color para las filas impares (por defecto gris claro)
    """
    # Verificar que sea un tipo de tabla compatible
    if not isinstance(tabla, (QTableView, QTableWidget)):
        raise TypeError("El objeto debe ser QTableView o QTableWidget")
    
    # Establecer los colores por defecto si no se especifican
    if color_claro is None:
        color_claro = QColor(255, 255, 255)  # Blanco
    if color_oscuro is None:
        color_oscuro = QColor(240, 240, 240)  # Gris claro
    
    # Activar coloración de filas alternas
    tabla.setAlternatingRowColors(True)
    
    # Obtener y configurar la paleta
    paleta = tabla.palette()
    paleta.setColor(QPalette.Base, color_claro)
    paleta.setColor(QPalette.AlternateBase, color_oscuro)
    tabla.setPalette(paleta)
    
    # Configuraciones adicionales para mejorar la apariencia
    tabla.setShowGrid(True)
    tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
    
    return tabla


def aplicar_estilo_tabla_completo(tabla):
    """
    Aplica un estilo completo a una tabla con filas alternadas,
    bordes definidos y otros ajustes visuales.
    
    Args:
        tabla: La tabla a la que aplicar el estilo (QTableView o QTableWidget)
    """
    # Aplicar filas alternadas básicas
    aplicar_filas_alternadas(tabla)
    
    # Aplicar estilo CSS para mejorar los bordes y la apariencia general
    tabla.setStyleSheet("""
        QTableView, QTableWidget {
            gridline-color: #d0d0d0;
            border: 1px solid #c0c0c0;
            border-radius: 0px;
            padding: 2px;
            background-color: #ffffff;
        }
        
        QHeaderView::section {
            background-color: #f0f0f0;
            padding: 4px;
            border: 1px solid #c0c0c0;
            font-weight: bold;
        }
        
        QTableView::item:selected, QTableWidget::item:selected {
            background-color: #a6c1e4;
            color: black;
        }
    """)
    
    return tabla
