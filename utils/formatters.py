"""
Utilidades para formateo de texto y valores numéricos utilizados en la aplicación.
Proporciona funciones para formatear precios, porcentajes y cantidades, así como 
para extraer números de textos formateados.
"""

def format_precio(precio, decimales=2):
    """
    Formatea un valor numérico como precio con separadores de miles y símbolo $.
    
    Args:
        precio (float): Valor numérico a formatear
        decimales (int): Cantidad de decimales a mostrar (por defecto 2)
    
    Returns:
        str: Precio formateado (ej: "$1,234.56")
    """
    try:
        return f"${precio:,.{decimales}f}"
    except:
        return f"${0:.{decimales}f}"


def extraer_numero(precio_formateado):
    """
    Extrae el valor numérico de una cadena que contiene un precio formateado.
    
    Args:
        precio_formateado (str): Cadena con precio formateado (ej: "$1,234.56")
    
    Returns:
        float: Valor numérico extraído
    """
    if not precio_formateado:
        return 0.0
        
    try:
        # Eliminar símbolos no numéricos excepto punto decimal
        texto_limpio = precio_formateado.replace('$', '').replace(',', '')
        return float(texto_limpio)
    except:
        return 0.0


def format_porcentaje(valor, decimales=1):
    """
    Formatea un valor numérico como porcentaje.
    
    Args:
        valor (float): Proporción decimal (ej: 0.25 para 25%)
        decimales (int): Cantidad de decimales a mostrar (por defecto 1)
    
    Returns:
        str: Porcentaje formateado (ej: "25.0%")
    """
    try:
        valor_porcentaje = valor * 100
        return f"{valor_porcentaje:.{decimales}f}%"
    except:
        return f"0.{'0' * decimales}%"


def format_cantidad(cantidad, unidad='', decimales=2):
    """
    Formatea una cantidad con su unidad de medida.
    
    Args:
        cantidad (float): Valor numérico a formatear
        unidad (str): Unidad de medida (opcional)
        decimales (int): Cantidad de decimales a mostrar (por defecto 2)
    
    Returns:
        str: Cantidad formateada con unidad (ej: "1.50 Kg")
    """
    try:
        cantidad_formateada = f"{cantidad:.{decimales}f}"
        return f"{cantidad_formateada} {unidad}" if unidad else cantidad_formateada
    except:
        valor_default = f"0.{'0' * decimales}"
        return f"{valor_default} {unidad}" if unidad else valor_default