import React, { useState, useMemo, useEffect } from 'react';
import {
  Plus,
  Trash2,
  Save,
  Clock,
  PieChart,
  DollarSign,
  Copy,
  AlertCircle,
  CheckCircle2,
  FileSpreadsheet,
  ChefHat
} from 'lucide-react';
import { Insumo, Receta, IngredienteReceta } from '../types';
import { CATEGORIAS_POSTRES, NIVELES_DIFICULTAD } from '../data/initialData';
import { calcularDetallesIngredientes, calcularCostoTotalReceta } from '../utils/calculations';
import { formatPrecio, formatCantidad } from '../utils/formatters';

interface RecetaTabProps {
  recetas: Receta[];
  insumos: Insumo[];
  onSaveReceta: (receta: Receta) => void;
  onDeleteReceta: (id: number) => void;
  selectedRecetaId?: number;
  onSelectRecetaId?: (id: number) => void;
}

export const RecetaTab: React.FC<RecetaTabProps> = ({
  recetas,
  insumos,
  onSaveReceta,
  onDeleteReceta,
  selectedRecetaId,
  onSelectRecetaId,
}) => {
  // Current editing recipe ID (null = new recipe)
  const [currentId, setCurrentId] = useState<number | null>(selectedRecetaId ?? (recetas[0]?.id ?? null));

  // Form State
  const [nombre, setNombre] = useState('');
  const [porciones, setPorciones] = useState(4);
  const [categoria, setCategoria] = useState(CATEGORIAS_POSTRES[0]);
  const [tiempoPrep, setTiempoPrep] = useState(30);
  const [tiempoCoccion, setTiempoCoccion] = useState(45);
  const [dificultad, setDificultad] = useState<'Fácil' | 'Intermedio' | 'Difícil' | 'Profesional'>('Fácil');
  const [margenSugerido, setMargenSugerido] = useState(30);
  const [ingredientes, setIngredientes] = useState<IngredienteReceta[]>([]);

  // Add ingredient selector state
  const [selectedInsumoId, setSelectedInsumoId] = useState<number>(insumos[0]?.id ?? 15);
  const [ingredientQuantity, setIngredientQuantity] = useState<number | ''>(100);

  // Status message
  const [notification, setNotification] = useState<{ text: string; type: 'success' | 'error' } | null>(null);

  const insumosMap = useMemo(() => {
    const map = new Map<number, Insumo>();
    insumos.forEach((i) => map.set(i.id, i));
    return map;
  }, [insumos]);

  // Load recipe data into form when currentId changes
  useEffect(() => {
    if (currentId !== null) {
      const receta = recetas.find((r) => r.id === currentId);
      if (receta) {
        setNombre(receta.nombre);
        setPorciones(receta.porciones);
        setCategoria(receta.categoria || CATEGORIAS_POSTRES[0]);
        setTiempoPrep(receta.tiempo_preparacion ?? 30);
        setTiempoCoccion(receta.tiempo_coccion ?? 45);
        setDificultad(receta.dificultad || 'Fácil');
        setMargenSugerido(receta.margen_sugerido ?? 30);
        setIngredientes(receta.ingredientes || []);
      }
    } else {
      // New recipe
      setNombre('');
      setPorciones(4);
      setCategoria(CATEGORIAS_POSTRES[0]);
      setTiempoPrep(30);
      setTiempoCoccion(45);
      setDificultad('Fácil');
      setMargenSugerido(30);
      setIngredientes([]);
    }
  }, [currentId, recetas]);

  // Construct current temporary recipe object for live calculation
  const currentRecetaObj: Receta = useMemo(() => {
    return {
      id: currentId ?? 0,
      nombre: nombre || 'Borrador de Receta',
      porciones: porciones > 0 ? porciones : 1,
      categoria,
      tiempo_preparacion: tiempoPrep,
      tiempo_coccion: tiempoCoccion,
      dificultad,
      margen_sugerido: margenSugerido,
      ingredientes,
    };
  }, [currentId, nombre, porciones, categoria, tiempoPrep, tiempoCoccion, dificultad, margenSugerido, ingredientes]);

  // Calculate ingredients detail and costs
  const detallesIngredientes = useMemo(() => {
    return calcularDetallesIngredientes(currentRecetaObj, insumosMap);
  }, [currentRecetaObj, insumosMap]);

  const costoTotalReceta = useMemo(() => {
    return calcularCostoTotalReceta(currentRecetaObj, insumosMap);
  }, [currentRecetaObj, insumosMap]);

  const costoPorPorcion = porciones > 0 ? costoTotalReceta / porciones : 0;
  const precioSugeridoMargen =
    margenSugerido < 100 ? costoTotalReceta / (1 - margenSugerido / 100) : costoTotalReceta * 2;
  const precioSugeridoPorcion = porciones > 0 ? precioSugeridoMargen / porciones : 0;

  const handleAddIngredient = () => {
    const qty = Number(ingredientQuantity);
    if (!selectedInsumoId || isNaN(qty) || qty <= 0) {
      setNotification({ text: 'Por favor ingrese una cantidad válida mayor a 0.', type: 'error' });
      return;
    }

    // Check if ingredient already exists in recipe
    const existingIndex = ingredientes.findIndex((item) => item.insumo_id === selectedInsumoId);
    if (existingIndex >= 0) {
      const updated = [...ingredientes];
      updated[existingIndex] = {
        ...updated[existingIndex],
        cantidad: updated[existingIndex].cantidad + qty,
      };
      setIngredientes(updated);
    } else {
      const newIng: IngredienteReceta = {
        id: `ing-${Date.now()}-${Math.random().toString(36).substr(2, 4)}`,
        insumo_id: selectedInsumoId,
        cantidad: qty,
      };
      setIngredientes([...ingredientes, newIng]);
    }

    setIngredientQuantity(100);
    setNotification({ text: 'Ingrediente añadido a la receta.', type: 'success' });
    setTimeout(() => setNotification(null), 2500);
  };

  const handleRemoveIngredient = (id: string) => {
    setIngredientes(ingredientes.filter((item) => item.id !== id));
  };

  const handleUpdateQuantity = (id: string, newQty: number) => {
    if (newQty <= 0) return;
    setIngredientes(
      ingredientes.map((item) => (item.id === id ? { ...item, cantidad: newQty } : item))
    );
  };

  const handleSaveRecipe = () => {
    if (!nombre.trim()) {
      setNotification({ text: 'Por favor ingrese un nombre para la receta.', type: 'error' });
      return;
    }
    if (ingredientes.length === 0) {
      setNotification({ text: 'La receta debe tener al menos un ingrediente.', type: 'error' });
      return;
    }

    const recipeToSave: Receta = {
      id: currentId ?? Date.now(),
      nombre: nombre.trim(),
      porciones: Number(porciones) || 1,
      categoria,
      tiempo_preparacion: Number(tiempoPrep) || 0,
      tiempo_coccion: Number(tiempoCoccion) || 0,
      dificultad,
      margen_sugerido: Number(margenSugerido) || 30,
      ingredientes,
    };

    onSaveReceta(recipeToSave);
    setCurrentId(recipeToSave.id);
    if (onSelectRecetaId) onSelectRecetaId(recipeToSave.id);

    setNotification({ text: `Receta "${recipeToSave.nombre}" guardada correctamente.`, type: 'success' });
    setTimeout(() => setNotification(null), 3000);
  };

  const handleDeleteCurrent = () => {
    if (currentId === null) return;
    if (window.confirm(`¿Estás seguro de eliminar la receta "${nombre}"?`)) {
      onDeleteReceta(currentId);
      const remaining = recetas.filter((r) => r.id !== currentId);
      if (remaining.length > 0) {
        setCurrentId(remaining[0].id);
      } else {
        setCurrentId(null);
      }
      setNotification({ text: 'Receta eliminada.', type: 'success' });
      setTimeout(() => setNotification(null), 2500);
    }
  };

  const handleDuplicateRecipe = () => {
    if (!nombre) return;
    const duplicated: Receta = {
      id: Date.now(),
      nombre: `${nombre} (Copia)`,
      porciones,
      categoria,
      tiempo_preparacion: tiempoPrep,
      tiempo_coccion: tiempoCoccion,
      dificultad,
      margen_sugerido: margenSugerido,
      ingredientes: ingredientes.map((i) => ({ ...i, id: `ing-${Date.now()}-${Math.random()}` })),
    };
    onSaveReceta(duplicated);
    setCurrentId(duplicated.id);
    setNotification({ text: `Receta duplicada como "${duplicated.nombre}".`, type: 'success' });
    setTimeout(() => setNotification(null), 3000);
  };

  const selectedInsumo = insumosMap.get(selectedInsumoId);

  return (
    <div className="space-y-6 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      {/* Notifications */}
      {notification && (
        <div
          className={`p-3.5 rounded-xl text-xs flex items-center gap-2 border transition-all ${
            notification.type === 'success'
              ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
              : 'bg-red-50 text-red-800 border-red-200'
          }`}
        >
          {notification.type === 'success' ? (
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
          ) : (
            <AlertCircle className="w-4 h-4 text-red-600 shrink-0" />
          )}
          <span className="font-medium">{notification.text}</span>
        </div>
      )}

      {/* Top Controls: Recipe Selector & Action Buttons */}
      <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-2xs flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="flex items-center gap-3 w-full md:w-auto">
          <label className="text-xs font-bold text-stone-700 whitespace-nowrap">
            Seleccionar receta:
          </label>
          <select
            id="select-receta"
            value={currentId ?? 'NEW'}
            onChange={(e) => {
              const val = e.target.value;
              const newId = val === 'NEW' ? null : Number(val);
              setCurrentId(newId);
              if (onSelectRecetaId && newId !== null) onSelectRecetaId(newId);
            }}
            className="w-full md:w-80 px-3 py-2 text-xs font-semibold rounded-xl border border-stone-300 bg-stone-50/50 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
          >
            <option value="NEW">+ Nueva receta en blanco...</option>
            {recetas.map((r) => (
              <option key={r.id} value={r.id}>
                {r.nombre} ({r.categoria || 'Repostería'})
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-wrap items-center gap-2 w-full md:w-auto justify-end">
          <button
            id="btn-new-recipe"
            onClick={() => setCurrentId(null)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border border-stone-300 bg-white hover:bg-stone-50 text-stone-700 rounded-xl transition-colors cursor-pointer"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Nueva</span>
          </button>

          {currentId !== null && (
            <>
              <button
                id="btn-duplicate-recipe"
                onClick={handleDuplicateRecipe}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border border-stone-300 bg-white hover:bg-stone-50 text-stone-700 rounded-xl transition-colors cursor-pointer"
                title="Duplicar receta actual"
              >
                <Copy className="w-3.5 h-3.5" />
                <span>Duplicar</span>
              </button>

              <button
                id="btn-delete-recipe"
                onClick={handleDeleteCurrent}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-red-600 border border-red-200 bg-red-50/50 hover:bg-red-100/50 rounded-xl transition-colors cursor-pointer"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>Eliminar</span>
              </button>
            </>
          )}

          <button
            id="btn-save-recipe"
            onClick={handleSaveRecipe}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold bg-orange-600 hover:bg-orange-700 text-white rounded-xl transition-all shadow-xs cursor-pointer"
          >
            <Save className="w-4 h-4" />
            <span>Guardar Receta</span>
          </button>
        </div>
      </div>

      {/* Main Grid: Left Form & Right Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 columns: Recipe Form & Ingredients */}
        <div className="lg:col-span-2 space-y-6">
          {/* Basic Info Card */}
          <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-2xs">
            <h3 className="text-sm font-bold text-stone-900 mb-4 flex items-center gap-2">
              <ChefHat className="w-4 h-4 text-orange-600" />
              <span>Información General de la Receta</span>
            </h3>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div className="sm:col-span-2">
                <label className="block font-semibold text-stone-700 mb-1">
                  Nombre del Postre / Receta *
                </label>
                <input
                  id="input-receta-nombre"
                  type="text"
                  value={nombre}
                  onChange={(e) => setNombre(e.target.value)}
                  placeholder="Ej: Torta Húmeda de Chocolate con Ganache"
                  className="w-full px-3.5 py-2 text-sm rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  required
                />
              </div>

              <div>
                <label className="block font-semibold text-stone-700 mb-1">
                  Tipo / Categoría de Postre
                </label>
                <select
                  id="select-receta-categoria"
                  value={categoria}
                  onChange={(e) => setCategoria(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border border-stone-300 bg-white focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                >
                  {CATEGORIAS_POSTRES.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block font-semibold text-stone-700 mb-1">
                  Número de Porciones (Rendimiento)
                </label>
                <input
                  id="input-receta-porciones"
                  type="number"
                  min="1"
                  max="1000"
                  value={porciones}
                  onChange={(e) => setPorciones(Math.max(1, Number(e.target.value)))}
                  className="w-full px-3 py-2 rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                />
              </div>

              <div>
                <label className="block font-semibold text-stone-700 mb-1">
                  Tiempo de Preparación (minutos)
                </label>
                <div className="relative">
                  <input
                    id="input-tiempo-prep"
                    type="number"
                    min="0"
                    value={tiempoPrep}
                    onChange={(e) => setTiempoPrep(Math.max(0, Number(e.target.value)))}
                    className="w-full px-3 py-2 pr-12 rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  />
                  <span className="absolute right-3 top-1/2 -translate-y-1/2 text-stone-400 font-medium">min</span>
                </div>
              </div>

              <div>
                <label className="block font-semibold text-stone-700 mb-1">
                  Tiempo de Cocción / Horno (minutos)
                </label>
                <div className="relative">
                  <input
                    id="input-tiempo-coccion"
                    type="number"
                    min="0"
                    value={tiempoCoccion}
                    onChange={(e) => setTiempoCoccion(Math.max(0, Number(e.target.value)))}
                    className="w-full px-3 py-2 pr-12 rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  />
                  <span className="absolute right-3 top-1/2 -translate-y-1/2 text-stone-400 font-medium">min</span>
                </div>
              </div>

              <div>
                <label className="block font-semibold text-stone-700 mb-1">
                  Nivel de Dificultad
                </label>
                <select
                  id="select-dificultad"
                  value={dificultad}
                  onChange={(e) => setDificultad(e.target.value as any)}
                  className="w-full px-3 py-2 rounded-xl border border-stone-300 bg-white focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                >
                  {NIVELES_DIFICULTAD.map((d) => (
                    <option key={d} value={d}>
                      {d}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block font-semibold text-stone-700 mb-1">
                  Margen de Utilidad Sugerido (%)
                </label>
                <div className="relative">
                  <input
                    id="input-margen-sugerido"
                    type="number"
                    min="0"
                    max="99"
                    value={margenSugerido}
                    onChange={(e) => setMargenSugerido(Math.min(99, Math.max(0, Number(e.target.value))))}
                    className="w-full px-3 py-2 pr-8 rounded-xl border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  />
                  <span className="absolute right-3 top-1/2 -translate-y-1/2 text-stone-400 font-medium">%</span>
                </div>
              </div>
            </div>
          </div>

          {/* Ingredients Section */}
          <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-2xs space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-stone-900 flex items-center gap-2">
                <FileSpreadsheet className="w-4 h-4 text-orange-600" />
                <span>Ingredientes de la Receta ({ingredientes.length})</span>
              </h3>
            </div>

            {/* Quick Add Ingredient Bar */}
            <div className="p-3.5 bg-stone-50 rounded-xl border border-stone-200 flex flex-col sm:flex-row items-end gap-3">
              <div className="flex-1 w-full">
                <label className="block text-[11px] font-semibold text-stone-600 mb-1">
                  Seleccionar Insumo del Catálogo:
                </label>
                <select
                  id="select-add-insumo"
                  value={selectedInsumoId}
                  onChange={(e) => setSelectedInsumoId(Number(e.target.value))}
                  className="w-full px-3 py-1.5 text-xs rounded-lg border border-stone-300 bg-white focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                >
                  {insumos.map((i) => (
                    <option key={i.id} value={i.id}>
                      {i.nombre} ({formatPrecio(i.precio)} / {i.contenido_neto} {i.unidad})
                    </option>
                  ))}
                </select>
              </div>

              <div className="w-full sm:w-32">
                <label className="block text-[11px] font-semibold text-stone-600 mb-1">
                  Cantidad ({selectedInsumo?.unidad || 'unidad'}):
                </label>
                <input
                  id="input-add-qty"
                  type="number"
                  step="any"
                  min="0.01"
                  value={ingredientQuantity}
                  onChange={(e) => setIngredientQuantity(e.target.value === '' ? '' : Number(e.target.value))}
                  placeholder="100"
                  className="w-full px-3 py-1.5 text-xs rounded-lg border border-stone-300 bg-white focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                />
              </div>

              <button
                id="btn-confirm-add-ingredient"
                onClick={handleAddIngredient}
                className="w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-4 py-1.5 text-xs font-semibold bg-stone-900 hover:bg-stone-800 text-white rounded-lg transition-colors cursor-pointer shrink-0"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Agregar</span>
              </button>
            </div>

            {/* Ingredients Table */}
            <div className="overflow-x-auto rounded-xl border border-stone-200">
              <table className="w-full text-left text-xs text-stone-700">
                <thead className="bg-stone-50 border-b border-stone-200 text-stone-600 font-semibold uppercase tracking-wider text-[10px]">
                  <tr>
                    <th className="py-2.5 px-3">Ingrediente</th>
                    <th className="py-2.5 px-3 text-right">Cantidad</th>
                    <th className="py-2.5 px-3 text-center">Unidad</th>
                    <th className="py-2.5 px-3 text-center">Rendimiento</th>
                    <th className="py-2.5 px-3 text-right">Precio Unit.</th>
                    <th className="py-2.5 px-3 text-right">Costo Ajustado</th>
                    <th className="py-2.5 px-3 text-center w-12">Acción</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-100">
                  {detallesIngredientes.length === 0 ? (
                    <tr>
                      <td colSpan={7} className="py-8 text-center text-stone-400 text-xs">
                        Aún no has agregado ingredientes a esta receta. Selecciona un insumo arriba.
                      </td>
                    </tr>
                  ) : (
                    detallesIngredientes.map((item) => (
                      <tr key={item.id} className="hover:bg-stone-50/70 transition-colors">
                        <td className="py-2.5 px-3 font-semibold text-stone-900">{item.nombre}</td>
                        <td className="py-2.5 px-3 text-right">
                          <input
                            type="number"
                            step="any"
                            min="0.01"
                            value={item.cantidad}
                            onChange={(e) => handleUpdateQuantity(item.id, Number(e.target.value))}
                            className="w-20 px-2 py-1 text-right text-xs rounded border border-stone-200 focus:outline-hidden focus:ring-1 focus:ring-orange-500"
                          />
                        </td>
                        <td className="py-2.5 px-3 text-center text-stone-500 font-medium">
                          {item.unidad}
                        </td>
                        <td className="py-2.5 px-3 text-center">
                          <span className="text-stone-600 font-mono text-[11px]">{item.rendimiento}%</span>
                        </td>
                        <td className="py-2.5 px-3 text-right font-mono text-stone-500 text-[11px]">
                          ${item.precio_unitario.toFixed(3)}
                        </td>
                        <td className="py-2.5 px-3 text-right font-semibold text-stone-900">
                          {formatPrecio(item.costo)}
                        </td>
                        <td className="py-2.5 px-3 text-center">
                          <button
                            onClick={() => handleRemoveIngredient(item.id)}
                            className="p-1 text-stone-400 hover:text-red-600 rounded transition-colors cursor-pointer"
                            title="Eliminar ingrediente"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        {/* Right 1 column: Recipe Cost Summary Card */}
        <div className="space-y-6">
          <div className="bg-white p-5 rounded-2xl border border-stone-200 shadow-2xs sticky top-20">
            <h3 className="text-sm font-bold text-stone-900 mb-4 flex items-center gap-2">
              <DollarSign className="w-4 h-4 text-orange-600" />
              <span>Resumen de Costos de la Receta</span>
            </h3>

            <div className="space-y-4">
              {/* Costo Total */}
              <div className="p-4 rounded-xl bg-orange-50/60 border border-orange-100">
                <span className="text-xs font-semibold text-orange-950">Costo Total de Ingredientes</span>
                <p className="text-2xl font-black text-orange-700 mt-1">
                  {formatPrecio(costoTotalReceta)}
                </p>
                <span className="text-[11px] text-orange-800/80">Para {porciones} porciones preparadas</span>
              </div>

              {/* Costo por porción */}
              <div className="p-4 rounded-xl bg-stone-50 border border-stone-200">
                <span className="text-xs font-semibold text-stone-600">Costo Base por Porción</span>
                <p className="text-xl font-bold text-stone-900 mt-1">
                  {formatPrecio(costoPorPorcion)}
                </p>
                <span className="text-[11px] text-stone-400">Solo materias primas</span>
              </div>

              {/* Margen sugerido y precio estimado */}
              <div className="p-4 rounded-xl bg-emerald-50/60 border border-emerald-100">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-emerald-950">Precio Venta Sugerido</span>
                  <span className="text-[11px] px-2 py-0.5 rounded-full bg-emerald-200/60 text-emerald-800 font-semibold">
                    {margenSugerido}% margen
                  </span>
                </div>
                <p className="text-2xl font-black text-emerald-700 mt-1">
                  {formatPrecio(precioSugeridoMargen)}
                </p>
                <div className="flex items-center justify-between text-[11px] text-emerald-800 mt-1 border-t border-emerald-200/50 pt-1.5">
                  <span>Porción sugerida:</span>
                  <span className="font-bold">{formatPrecio(precioSugeridoPorcion)}</span>
                </div>
              </div>

              {/* Recipe Meta Checklist */}
              <div className="pt-2 text-xs space-y-2 border-t border-stone-100">
                <div className="flex items-center justify-between text-stone-600">
                  <span className="flex items-center gap-1.5">
                    <Clock className="w-3.5 h-3.5 text-stone-400" />
                    <span>Tiempo Total:</span>
                  </span>
                  <span className="font-semibold text-stone-900">{tiempoPrep + tiempoCoccion} min</span>
                </div>
                <div className="flex items-center justify-between text-stone-600">
                  <span>Dificultad:</span>
                  <span className="font-semibold text-stone-900">{dificultad}</span>
                </div>
                <div className="flex items-center justify-between text-stone-600">
                  <span>Ingredientes activos:</span>
                  <span className="font-semibold text-stone-900">{ingredientes.length}</span>
                </div>
              </div>

              <div className="pt-2">
                <button
                  onClick={handleSaveRecipe}
                  className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 text-xs font-semibold bg-orange-600 hover:bg-orange-700 text-white rounded-xl transition-all shadow-xs cursor-pointer"
                >
                  <Save className="w-4 h-4" />
                  <span>Guardar Receta</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
