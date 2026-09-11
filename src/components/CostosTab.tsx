import React, { useState, useMemo } from 'react';
import {
  Calculator,
  Download,
  Printer,
  TrendingUp,
  Clock,
  Check,
  AlertCircle,
  Layers,
  Sparkles,
  Info
} from 'lucide-react';
import { Insumo, Receta, ParametrosProduccion } from '../types';
import { calcularCostosProduccion } from '../utils/calculations';
import { formatPrecio, formatPorcentaje } from '../utils/formatters';

interface CostosTabProps {
  recetas: Receta[];
  insumos: Insumo[];
  parametros: ParametrosProduccion;
  onUpdateParametros: (params: ParametrosProduccion) => void;
  selectedRecetaId?: number;
  onSelectRecetaId?: (id: number) => void;
}

export const CostosTab: React.FC<CostosTabProps> = ({
  recetas,
  insumos,
  parametros,
  onUpdateParametros,
  selectedRecetaId,
  onSelectRecetaId,
}) => {
  const [recetaId, setRecetaId] = useState<number | ''>(
    selectedRecetaId ?? (recetas[0]?.id ?? '')
  );

  const insumosMap = useMemo(() => {
    const map = new Map<number, Insumo>();
    insumos.forEach((i) => map.set(i.id, i));
    return map;
  }, [insumos]);

  const currentReceta = useMemo(() => {
    return recetas.find((r) => r.id === Number(recetaId)) || null;
  }, [recetas, recetaId]);

  // Compute production costs
  const resultadoCostos = useMemo(() => {
    if (!currentReceta) return null;
    return calcularCostosProduccion(currentReceta, insumosMap, parametros);
  }, [currentReceta, insumosMap, parametros]);

  // Handle parameter field updates
  const handleParamChange = (field: keyof ParametrosProduccion, value: number) => {
    onUpdateParametros({
      ...parametros,
      [field]: value,
    });
  };

  const handleExportExcel = () => {
    if (!currentReceta || !resultadoCostos) return;

    const lines = [
      `INFORME DE COSTOS DE PRODUCCIÓN - iRecipe`,
      `Fecha: ${new Date().toLocaleDateString('es-CO')}`,
      ``,
      `DATOS DE LA RECETA`,
      `Receta,${currentReceta.nombre}`,
      `Categoría,${currentReceta.categoria}`,
      `Porciones Base,${currentReceta.porciones}`,
      `Factor de Rendimiento,${parametros.factor_rendimiento}`,
      `Porciones Ajustadas,${resultadoCostos.porciones_ajustadas}`,
      `Tiempo Preparación,${currentReceta.tiempo_preparacion} min`,
      `Tiempo Cocción,${currentReceta.tiempo_coccion} min`,
      `Tiempo Total,${resultadoCostos.tiempo_total} min`,
      ``,
      `PARÁMETROS DE PRODUCCIÓN MENSUALES`,
      `Sueldo Mensual,$ ${parametros.sueldo_mensual}`,
      `Días Laborables al Mes,${parametros.dias_laborables}`,
      `Costo Servicios Mensuales,$ ${parametros.costo_servicios}`,
      `Otros Costos Indirectos,$ ${parametros.costo_indirecto}`,
      `Margen de Utilidad,${parametros.margen_utilidad}%`,
      ``,
      `DESGLOSE DE COSTOS`,
      `Concepto,Monto (COP)`,
      `Costo Total de Ingredientes,$ ${resultadoCostos.costo_ingredientes_total.toFixed(2)}`,
      `Costo de Mano de Obra,$ ${resultadoCostos.costo_mano_obra.toFixed(2)}`,
      `Costo de Servicios,$ ${resultadoCostos.costo_servicios_unidad.toFixed(2)}`,
      `Otros Costos Indirectos,$ ${resultadoCostos.costos_indirectos.toFixed(2)}`,
      `COSTO TOTAL DE PRODUCCIÓN,$ ${resultadoCostos.costo_total_unidad.toFixed(2)}`,
      `Margen de Utilidad ($),$ ${resultadoCostos.valor_margen.toFixed(2)}`,
      `PRECIO DE VENTA SUGERIDO,$ ${resultadoCostos.precio_venta.toFixed(2)}`,
      `Costo por Porción Ajustada,$ ${resultadoCostos.costo_por_porcion.toFixed(2)}`,
      `Precio Sugerido por Porción,$ ${(resultadoCostos.precio_venta / resultadoCostos.porciones_ajustadas).toFixed(2)}`,
    ];

    const csvContent = 'data:text/csv;charset=utf-8,\uFEFF' + lines.join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `Costos_${currentReceta.nombre.replace(/\s+/g, '_')}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      {/* Header & Recipe Selection */}
      <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-2xs flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="flex flex-col sm:flex-row sm:items-center gap-3 w-full md:w-auto">
          <label className="text-xs font-bold text-stone-700 whitespace-nowrap">
            Seleccionar receta para costear:
          </label>
          <select
            id="select-costos-receta"
            value={recetaId}
            onChange={(e) => {
              const val = e.target.value === '' ? '' : Number(e.target.value);
              setRecetaId(val);
              if (onSelectRecetaId && val !== '') onSelectRecetaId(val);
            }}
            className="w-full sm:w-80 px-3 py-2 text-xs font-semibold rounded-xl border border-stone-300 bg-stone-50/50 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
          >
            {recetas.length === 0 ? (
              <option value="">No hay recetas creadas</option>
            ) : (
              recetas.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.nombre} ({r.porciones} porciones)
                </option>
              ))
            )}
          </select>
        </div>

        <div className="flex items-center gap-2 w-full md:w-auto justify-end">
          <button
            id="btn-exportar-excel"
            onClick={handleExportExcel}
            disabled={!currentReceta}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium border border-stone-300 bg-white hover:bg-stone-50 text-stone-700 rounded-xl transition-colors disabled:opacity-50 cursor-pointer"
          >
            <Download className="w-4 h-4 text-emerald-600" />
            <span>Exportar a Excel</span>
          </button>

          <button
            id="btn-exportar-pdf"
            onClick={handlePrint}
            disabled={!currentReceta}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-semibold bg-stone-900 hover:bg-stone-800 text-white rounded-xl transition-colors disabled:opacity-50 cursor-pointer shadow-xs"
          >
            <Printer className="w-4 h-4" />
            <span>Imprimir Reporte</span>
          </button>
        </div>
      </div>

      {!currentReceta ? (
        <div className="bg-white p-12 rounded-2xl border border-stone-200 text-center space-y-3">
          <Calculator className="w-12 h-12 text-stone-300 mx-auto" />
          <h3 className="text-base font-bold text-stone-800">Seleccione una receta</h3>
          <p className="text-xs text-stone-500 max-w-md mx-auto">
            Seleccione una receta en el menú desplegable superior o crea una en la pestaña "Receta Estándar" para calcular sus costos de mano de obra, servicios y precio de venta.
          </p>
        </div>
      ) : resultadoCostos ? (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left Column: Parameters & Cost Breakdown Table (7 cols) */}
          <div className="lg:col-span-7 space-y-6">
            {/* Parámetros de Producción */}
            <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-2xs space-y-4">
              <div className="flex items-center justify-between border-b border-stone-100 pb-3">
                <h3 className="text-sm font-bold text-stone-900 flex items-center gap-2">
                  <Calculator className="w-4 h-4 text-orange-600" />
                  <span>Parámetros de Producción</span>
                </h3>
                <span className="text-[11px] text-stone-400">Valores mensuales y de mano de obra</span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                {/* Sueldo mensual */}
                <div>
                  <label className="block font-semibold text-stone-700 mb-1">
                    Sueldo Mensual ($ COP):
                  </label>
                  <input
                    id="input-sueldo-mensual"
                    type="number"
                    step="50000"
                    min="0"
                    value={parametros.sueldo_mensual}
                    onChange={(e) => handleParamChange('sueldo_mensual', Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  />
                  <span className="text-[10px] text-stone-400 mt-0.5 block">
                    Costo base por minuto: ${resultadoCostos.costo_minuto_mo.toFixed(2)}/min
                  </span>
                </div>

                {/* Días laborables */}
                <div>
                  <label className="block font-semibold text-stone-700 mb-1">
                    Días Laborables al Mes:
                  </label>
                  <input
                    id="input-dias-laborables"
                    type="number"
                    min="1"
                    max="31"
                    value={parametros.dias_laborables}
                    onChange={(e) => handleParamChange('dias_laborables', Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  />
                  <span className="text-[10px] text-stone-400 mt-0.5 block">
                    Base: {parametros.dias_laborables * 24} horas mensuales
                  </span>
                </div>

                {/* Costos servicios mensuales */}
                <div>
                  <label className="block font-semibold text-stone-700 mb-1">
                    Costos Servicios Mensuales ($ COP):
                  </label>
                  <input
                    id="input-costo-servicios"
                    type="number"
                    step="10000"
                    min="0"
                    value={parametros.costo_servicios}
                    onChange={(e) => handleParamChange('costo_servicios', Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  />
                  <span className="text-[10px] text-stone-400 mt-0.5 block">
                    Energía, gas, agua: ${resultadoCostos.costo_minuto_serv.toFixed(2)}/min
                  </span>
                </div>

                {/* Otros costos indirectos */}
                <div>
                  <label className="block font-semibold text-stone-700 mb-1">
                    Otros Costos Indirectos ($ COP):
                  </label>
                  <input
                    id="input-costo-indirecto"
                    type="number"
                    step="500"
                    min="0"
                    value={parametros.costo_indirecto}
                    onChange={(e) => handleParamChange('costo_indirecto', Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  />
                  <span className="text-[10px] text-stone-400 mt-0.5 block">
                    Empaque, transporte, consumibles
                  </span>
                </div>

                {/* Factor de rendimiento */}
                <div>
                  <label className="block font-semibold text-stone-700 mb-1">
                    Factor de Rendimiento:
                  </label>
                  <input
                    id="input-factor-rendimiento"
                    type="number"
                    step="0.1"
                    min="0.1"
                    max="2.0"
                    value={parametros.factor_rendimiento}
                    onChange={(e) => handleParamChange('factor_rendimiento', Number(e.target.value))}
                    className="w-full px-3 py-2 rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  />
                  <span className="text-[10px] text-stone-400 mt-0.5 block">
                    1.0 = 100% de la receta esperada
                  </span>
                </div>

                {/* Margen de utilidad */}
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <label className="block font-semibold text-stone-700">
                      Margen de Utilidad Deseado (%):
                    </label>
                    <span className="font-bold text-orange-600">{parametros.margen_utilidad}%</span>
                  </div>
                  <input
                    id="input-margen-utilidad"
                    type="range"
                    min="0"
                    max="90"
                    step="1"
                    value={parametros.margen_utilidad}
                    onChange={(e) => handleParamChange('margen_utilidad', Number(e.target.value))}
                    className="w-full accent-orange-600 cursor-pointer"
                  />
                  <div className="flex justify-between text-[10px] text-stone-400 mt-0.5">
                    <span>10%</span>
                    <span>30% (Recomendado)</span>
                    <span>50%</span>
                    <span>70%+</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Desglose de Costos Table */}
            <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-2xs space-y-4">
              <h3 className="text-sm font-bold text-stone-900 flex items-center gap-2">
                <Layers className="w-4 h-4 text-orange-600" />
                <span>Desglose Analítico de Costos</span>
              </h3>

              <div className="overflow-hidden rounded-xl border border-stone-200">
                <table className="w-full text-xs text-stone-700 text-left">
                  <thead className="bg-stone-50 border-b border-stone-200 text-stone-600 font-semibold uppercase text-[10px]">
                    <tr>
                      <th className="py-2.5 px-4">Concepto de Costo</th>
                      <th className="py-2.5 px-4 text-right">Monto ($ COP)</th>
                      <th className="py-2.5 px-4 text-right">% del Costo</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-stone-100">
                    <tr>
                      <td className="py-3 px-4 font-medium text-stone-800">
                        1. Materias Primas / Ingredientes
                      </td>
                      <td className="py-3 px-4 text-right font-semibold text-stone-900">
                        {formatPrecio(resultadoCostos.costo_ingredientes_total)}
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-stone-500">
                        {resultadoCostos.costo_total_unidad > 0
                          ? ((resultadoCostos.costo_ingredientes_total / resultadoCostos.costo_total_unidad) * 100).toFixed(1) + '%'
                          : '0%'}
                      </td>
                    </tr>

                    <tr>
                      <td className="py-3 px-4 font-medium text-stone-800">
                        2. Mano de Obra ({resultadoCostos.tiempo_total} min)
                      </td>
                      <td className="py-3 px-4 text-right font-semibold text-stone-900">
                        {formatPrecio(resultadoCostos.costo_mano_obra)}
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-stone-500">
                        {resultadoCostos.costo_total_unidad > 0
                          ? ((resultadoCostos.costo_mano_obra / resultadoCostos.costo_total_unidad) * 100).toFixed(1) + '%'
                          : '0%'}
                      </td>
                    </tr>

                    <tr>
                      <td className="py-3 px-4 font-medium text-stone-800">
                        3. Servicios (Gas, Electricidad, Agua)
                      </td>
                      <td className="py-3 px-4 text-right font-semibold text-stone-900">
                        {formatPrecio(resultadoCostos.costo_servicios_unidad)}
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-stone-500">
                        {resultadoCostos.costo_total_unidad > 0
                          ? ((resultadoCostos.costo_servicios_unidad / resultadoCostos.costo_total_unidad) * 100).toFixed(1) + '%'
                          : '0%'}
                      </td>
                    </tr>

                    <tr>
                      <td className="py-3 px-4 font-medium text-stone-800">
                        4. Otros Costos Indirectos (Empaque)
                      </td>
                      <td className="py-3 px-4 text-right font-semibold text-stone-900">
                        {formatPrecio(resultadoCostos.costos_indirectos)}
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-stone-500">
                        {resultadoCostos.costo_total_unidad > 0
                          ? ((resultadoCostos.costos_indirectos / resultadoCostos.costo_total_unidad) * 100).toFixed(1) + '%'
                          : '0%'}
                      </td>
                    </tr>

                    {/* Costo Total Producción */}
                    <tr className="bg-stone-50/80 font-bold border-t-2 border-stone-200">
                      <td className="py-3 px-4 text-stone-900">
                        COSTO TOTAL DE PRODUCCIÓN (Lote Completo)
                      </td>
                      <td className="py-3 px-4 text-right text-stone-900 text-sm">
                        {formatPrecio(resultadoCostos.costo_total_unidad)}
                      </td>
                      <td className="py-3 px-4 text-right text-stone-700">100.0%</td>
                    </tr>

                    {/* Margen de Ganancia */}
                    <tr className="bg-emerald-50/40">
                      <td className="py-3 px-4 font-semibold text-emerald-900">
                        + Margen de Utilidad ({parametros.margen_utilidad}%)
                      </td>
                      <td className="py-3 px-4 text-right font-bold text-emerald-700 text-sm">
                        {formatPrecio(resultadoCostos.valor_margen)}
                      </td>
                      <td className="py-3 px-4 text-right font-medium text-emerald-600">
                        Ganancia neta
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

              {/* Visual Proportion Bar */}
              <div className="space-y-1.5 pt-2">
                <span className="text-[11px] font-semibold text-stone-500">
                  Composición del Costo de Producción:
                </span>
                <div className="h-3 w-full bg-stone-100 rounded-full overflow-hidden flex">
                  {resultadoCostos.costo_total_unidad > 0 && (
                    <>
                      <div
                        style={{
                          width: `${(resultadoCostos.costo_ingredientes_total / resultadoCostos.costo_total_unidad) * 100}%`,
                        }}
                        className="bg-orange-500 h-full"
                        title="Ingredientes"
                      />
                      <div
                        style={{
                          width: `${(resultadoCostos.costo_mano_obra / resultadoCostos.costo_total_unidad) * 100}%`,
                        }}
                        className="bg-amber-400 h-full"
                        title="Mano de Obra"
                      />
                      <div
                        style={{
                          width: `${(resultadoCostos.costo_servicios_unidad / resultadoCostos.costo_total_unidad) * 100}%`,
                        }}
                        className="bg-blue-400 h-full"
                        title="Servicios"
                      />
                      <div
                        style={{
                          width: `${(resultadoCostos.costos_indirectos / resultadoCostos.costo_total_unidad) * 100}%`,
                        }}
                        className="bg-purple-400 h-full"
                        title="Indirectos"
                      />
                    </>
                  )}
                </div>
                <div className="flex flex-wrap items-center gap-3 text-[10px] text-stone-500">
                  <span className="flex items-center gap-1">
                    <span className="w-2 h-2 rounded-full bg-orange-500 inline-block" /> Ingredientes
                  </span>
                  <span className="flex items-center gap-1">
                    <span className="w-2 h-2 rounded-full bg-amber-400 inline-block" /> Mano de Obra
                  </span>
                  <span className="flex items-center gap-1">
                    <span className="w-2 h-2 rounded-full bg-blue-400 inline-block" /> Servicios
                  </span>
                  <span className="flex items-center gap-1">
                    <span className="w-2 h-2 rounded-full bg-purple-400 inline-block" /> Indirectos
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column: Suggested Price & Recipe Details (5 cols) */}
          <div className="lg:col-span-5 space-y-6">
            {/* Suggested Sale Price Card */}
            <div className="bg-gradient-to-br from-orange-600 to-amber-700 p-6 rounded-2xl text-white shadow-md space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-orange-200">
                  Precio Sugerido de Venta
                </span>
                <span className="text-xs px-2.5 py-0.5 rounded-full bg-white/20 font-bold backdrop-blur-xs">
                  {parametros.margen_utilidad}% Margen
                </span>
              </div>

              <div>
                <p className="text-3xl sm:text-4xl font-black tracking-tight">
                  {formatPrecio(resultadoCostos.precio_venta)}
                </p>
                <p className="text-xs text-orange-200 mt-1">
                  Por lote completo de {resultadoCostos.porciones_ajustadas.toFixed(1)} porciones
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3 pt-3 border-t border-white/20">
                <div className="bg-white/10 p-3 rounded-xl backdrop-blur-xs">
                  <span className="text-[11px] text-orange-200">Precio por Porción:</span>
                  <p className="text-lg font-bold text-white mt-0.5">
                    {formatPrecio(resultadoCostos.precio_venta / resultadoCostos.porciones_ajustadas)}
                  </p>
                </div>
                <div className="bg-white/10 p-3 rounded-xl backdrop-blur-xs">
                  <span className="text-[11px] text-orange-200">Costo por Porción:</span>
                  <p className="text-lg font-bold text-white mt-0.5">
                    {formatPrecio(resultadoCostos.costo_por_porcion)}
                  </p>
                </div>
              </div>

              <div className="p-3 bg-black/15 rounded-xl text-xs space-y-1">
                <div className="flex justify-between text-orange-100">
                  <span>Ganancia Neta por Lote:</span>
                  <span className="font-bold text-white">+{formatPrecio(resultadoCostos.valor_margen)}</span>
                </div>
                <div className="flex justify-between text-orange-100">
                  <span>Ganancia por Porción:</span>
                  <span className="font-bold text-white">
                    +{formatPrecio(resultadoCostos.valor_margen / resultadoCostos.porciones_ajustadas)}
                  </span>
                </div>
              </div>
            </div>

            {/* Recipe Information Card */}
            <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-2xs space-y-4">
              <h3 className="text-sm font-bold text-stone-900 flex items-center gap-2">
                <Info className="w-4 h-4 text-orange-600" />
                <span>Ficha Técnica de la Receta</span>
              </h3>

              <div className="space-y-3 text-xs">
                <div className="flex items-center justify-between pb-2 border-b border-stone-100">
                  <span className="text-stone-500">Postre / Producto:</span>
                  <span className="font-bold text-stone-900">{currentReceta.nombre}</span>
                </div>

                <div className="flex items-center justify-between pb-2 border-b border-stone-100">
                  <span className="text-stone-500">Categoría:</span>
                  <span className="font-semibold text-stone-800">{currentReceta.categoria}</span>
                </div>

                <div className="flex items-center justify-between pb-2 border-b border-stone-100">
                  <span className="text-stone-500">Porciones Planificadas:</span>
                  <span className="font-semibold text-stone-900">
                    {currentReceta.porciones} ({resultadoCostos.porciones_ajustadas.toFixed(1)} con factor {parametros.factor_rendimiento})
                  </span>
                </div>

                <div className="flex items-center justify-between pb-2 border-b border-stone-100">
                  <span className="text-stone-500">Tiempos de Elaboración:</span>
                  <span className="font-semibold text-stone-900">
                    {currentReceta.tiempo_preparacion}m prep + {currentReceta.tiempo_coccion}m cocción ({resultadoCostos.tiempo_total} min)
                  </span>
                </div>

                <div className="flex items-center justify-between pb-2 border-b border-stone-100">
                  <span className="text-stone-500">Costo Base Solo Ingredientes:</span>
                  <span className="font-bold text-orange-700">
                    {formatPrecio(resultadoCostos.costo_ingredientes_total)}
                  </span>
                </div>

                <div className="flex items-center justify-between">
                  <span className="text-stone-500">Ingredientes Requeridos:</span>
                  <span className="font-semibold text-stone-900">
                    {currentReceta.ingredientes.length} items
                  </span>
                </div>
              </div>
            </div>

            {/* Break-even tip */}
            <div className="bg-stone-50 p-4 rounded-2xl border border-stone-200 text-xs text-stone-600 space-y-2">
              <div className="flex items-center gap-1.5 font-bold text-stone-800">
                <TrendingUp className="w-4 h-4 text-emerald-600" />
                <span>Consejo de Rentabilidad</span>
              </div>
              <p className="text-[11px] leading-relaxed">
                El precio sugerido de venta cubre el 100% de los costos directos (ingredientes), costos indirectos (empaques), el tiempo efectivo de mano de obra y el consumo de energía/gas para generar un beneficio neto del {parametros.margen_utilidad}%.
              </p>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};
