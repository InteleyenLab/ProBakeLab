/**
 * Formats a numeric value into currency format with commas and $ sign.
 * E.g. 1400000 -> "$1,400,000.00"
 */
export function formatPrecio(precio: number, decimales = 2): string {
  if (isNaN(precio) || precio === null || precio === undefined) {
    return `$0.${'0'.repeat(decimales)}`;
  }
  return `$${precio.toLocaleString('es-CO', {
    minimumFractionDigits: decimales,
    maximumFractionDigits: decimales
  })}`;
}

/**
 * Formats percentage value
 * E.g. 30 -> "30.0%"
 */
export function formatPorcentaje(valor: number, decimales = 1): string {
  if (isNaN(valor) || valor === null || valor === undefined) {
    return `0.${'0'.repeat(decimales)}%`;
  }
  return `${valor.toFixed(decimales)}%`;
}

/**
 * Formats quantity with unit
 * E.g. (250, "Gr") -> "250.00 Gr"
 */
export function formatCantidad(cantidad: number, unidad = '', decimales = 2): string {
  if (isNaN(cantidad) || cantidad === null || cantidad === undefined) {
    return `0.${'0'.repeat(decimales)} ${unidad}`.trim();
  }
  const formatted = cantidad.toLocaleString('es-CO', {
    minimumFractionDigits: decimales,
    maximumFractionDigits: decimales
  });
  return unidad ? `${formatted} ${unidad}` : formatted;
}
