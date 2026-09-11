import { Insumo, Receta, IngredienteDetalle, ParametrosProduccion, ResultadoCostos } from '../types';

/**
 * Calculates details and cost for ingredients in a recipe
 */
export function calcularDetallesIngredientes(
  receta: Receta,
  insumosMap: Map<number, Insumo>
): IngredienteDetalle[] {
  return receta.ingredientes.map((item) => {
    const insumo = insumosMap.get(item.insumo_id);
    if (!insumo) {
      return {
        id: item.id,
        insumo_id: item.insumo_id,
        nombre: 'Insumo no encontrado',
        cantidad: item.cantidad,
        unidad: '',
        contenido_neto: 1,
        precio_insumo: 0,
        rendimiento: 100,
        precio_unitario: 0,
        costo: 0,
      };
    }

    const contenidoNeto = insumo.contenido_neto > 0 ? insumo.contenido_neto : 1;
    const rendimiento = insumo.rendimiento > 0 ? insumo.rendimiento : 100;
    const precioUnitario = insumo.precio / contenidoNeto;
    // Formula from Python repository: (cantidad * precio_unitario) * (100 / rendimiento)
    const costo = (item.cantidad * precioUnitario) * (100 / rendimiento);

    return {
      id: item.id,
      insumo_id: insumo.id,
      nombre: insumo.nombre,
      cantidad: item.cantidad,
      unidad: insumo.unidad,
      contenido_neto: contenidoNeto,
      precio_insumo: insumo.precio,
      rendimiento: rendimiento,
      precio_unitario: precioUnitario,
      costo: costo,
    };
  });
}

/**
 * Calculates total cost of ingredients for a recipe
 */
export function calcularCostoTotalReceta(
  receta: Receta,
  insumosMap: Map<number, Insumo>
): number {
  const ingredientes = calcularDetallesIngredientes(receta, insumosMap);
  return ingredientes.reduce((sum, item) => sum + item.costo, 0);
}

/**
 * Calculates comprehensive production costs and sales price
 */
export function calcularCostosProduccion(
  receta: Receta,
  insumosMap: Map<number, Insumo>,
  parametros: ParametrosProduccion
): ResultadoCostos {
  const costoIngredientesTotal = calcularCostoTotalReceta(receta, insumosMap);
  const porciones = receta.porciones > 0 ? receta.porciones : 1;
  const tiempoPrep = receta.tiempo_preparacion || 30;
  const tiempoCoccion = receta.tiempo_coccion || 45;
  const tiempoTotal = tiempoPrep + tiempoCoccion;

  const porcionesAjustadas = porciones * (parametros.factor_rendimiento || 1.0);

  // Minutes base (reference from original code: days * 24 * 60)
  const minutosLaborables = (parametros.dias_laborables || 30) * 24 * 60;

  let costoMinutoMO = 0;
  let costoMinutoServ = 0;
  let costoManoObra = 0;
  let costoServicios = 0;

  if (minutosLaborables > 0) {
    costoMinutoMO = (parametros.sueldo_mensual || 0) / minutosLaborables;
    costoMinutoServ = (parametros.costo_servicios || 0) / minutosLaborables;

    costoManoObra = costoMinutoMO * tiempoTotal;
    costoServicios = costoMinutoServ * tiempoTotal;
  }

  const costosIndirectos = parametros.costo_indirecto || 0;

  // Total unit cost for recipe batch
  const costoTotalUnidad = costoIngredientesTotal + costoManoObra + costoServicios + costosIndirectos;

  const margen = (parametros.margen_utilidad || 0) / 100;
  let precioVenta = 0;
  if (margen < 1) {
    precioVenta = costoTotalUnidad / (1 - margen);
  } else {
    precioVenta = costoTotalUnidad * 2;
  }

  const valorMargen = precioVenta - costoTotalUnidad;
  const costoPorPorcion = porcionesAjustadas > 0 ? costoTotalUnidad / porcionesAjustadas : 0;

  return {
    costo_ingredientes_total: costoIngredientesTotal,
    costo_ingredientes_unidad: costoIngredientesTotal,
    costo_mano_obra: costoManoObra,
    costo_servicios_unidad: costoServicios,
    costos_indirectos: costosIndirectos,
    costo_total_unidad: costoTotalUnidad,
    valor_margen: valorMargen,
    precio_venta: precioVenta,
    porciones_ajustadas: porcionesAjustadas,
    costo_por_porcion: costoPorPorcion,
    tiempo_total: tiempoTotal,
    costo_minuto_mo: costoMinutoMO,
    costo_minuto_serv: costoMinutoServ,
  };
}
