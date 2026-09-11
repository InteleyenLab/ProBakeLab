import React, { useState, useEffect } from 'react';
import { X, Check, AlertCircle } from 'lucide-react';
import { Insumo } from '../types';
import { UNIDADES_ESTANDAR } from '../data/initialData';

interface InsumoModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (insumo: Omit<Insumo, 'id'> | Insumo) => void;
  initialData?: Insumo | null;
}

export const InsumoModal: React.FC<InsumoModalProps> = ({
  isOpen,
  onClose,
  onSave,
  initialData,
}) => {
  const [nombre, setNombre] = useState('');
  const [contenidoNeto, setContenidoNeto] = useState<number | ''>(1000);
  const [unidad, setUnidad] = useState('Gr');
  const [rendimiento, setRendimiento] = useState<number | ''>(100);
  const [precio, setPrecio] = useState<number | ''>(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (initialData) {
      setNombre(initialData.nombre);
      setContenidoNeto(initialData.contenido_neto);
      setUnidad(initialData.unidad);
      setRendimiento(initialData.rendimiento ?? 100);
      setPrecio(initialData.precio);
    } else {
      setNombre('');
      setContenidoNeto(1000);
      setUnidad('Gr');
      setRendimiento(100);
      setPrecio(0);
    }
    setError(null);
  }, [initialData, isOpen]);

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!nombre.trim()) {
      setError('El nombre del insumo es obligatorio.');
      return;
    }
    const net = Number(contenidoNeto);
    if (isNaN(net) || net <= 0) {
      setError('El contenido neto debe ser mayor que 0.');
      return;
    }
    const pr = Number(precio);
    if (isNaN(pr) || pr < 0) {
      setError('El precio debe ser un número válido.');
      return;
    }
    const rend = Number(rendimiento);
    if (isNaN(rend) || rend <= 0 || rend > 200) {
      setError('El rendimiento debe estar entre 1% y 200%.');
      return;
    }

    const today = new Date().toISOString().split('T')[0];

    if (initialData) {
      onSave({
        ...initialData,
        nombre: nombre.trim(),
        contenido_neto: net,
        unidad,
        rendimiento: rend,
        precio: pr,
        fecha_actualizacion: today,
      });
    } else {
      onSave({
        nombre: nombre.trim(),
        contenido_neto: net,
        unidad,
        rendimiento: rend,
        precio: pr,
        fecha_actualizacion: today,
      });
    }

    onClose();
  };

  const calculatedUnitPrice =
    typeof precio === 'number' && typeof contenidoNeto === 'number' && contenidoNeto > 0
      ? precio / contenidoNeto
      : 0;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-xs p-4">
      <div className="bg-white rounded-2xl shadow-xl border border-stone-200 w-full max-w-md overflow-hidden animate-in fade-in zoom-in-95 duration-150">
        <div className="flex items-center justify-between px-6 py-4 border-b border-stone-100 bg-stone-50">
          <h3 className="font-semibold text-stone-900 text-base">
            {initialData ? 'Editar Insumo' : 'Agregar Nuevo Insumo'}
          </h3>
          <button
            onClick={onClose}
            className="text-stone-400 hover:text-stone-600 p-1 rounded-lg hover:bg-stone-200 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {error && (
            <div className="p-3 bg-red-50 text-red-700 text-xs rounded-xl flex items-center gap-2 border border-red-200">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-stone-700 mb-1">
              Nombre del Insumo *
            </label>
            <input
              id="input-insumo-nombre"
              type="text"
              value={nombre}
              onChange={(e) => setNombre(e.target.value)}
              placeholder="Ej: Harina de Trigo Especial"
              className="w-full px-3 py-2 text-sm rounded-lg border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500 focus:border-orange-500"
              required
              autoFocus
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-stone-700 mb-1">
                Contenido Neto *
              </label>
              <input
                id="input-insumo-contenido"
                type="number"
                step="any"
                min="0.01"
                value={contenidoNeto}
                onChange={(e) => setContenidoNeto(e.target.value === '' ? '' : Number(e.target.value))}
                placeholder="1000"
                className="w-full px-3 py-2 text-sm rounded-lg border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-stone-700 mb-1">
                Unidad de Medida
              </label>
              <select
                id="select-insumo-unidad"
                value={unidad}
                onChange={(e) => setUnidad(e.target.value)}
                className="w-full px-3 py-2 text-sm rounded-lg border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500 bg-white"
              >
                {UNIDADES_ESTANDAR.map((u) => (
                  <option key={u} value={u}>
                    {u}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-stone-700 mb-1">
                Precio de Compra ($ COP) *
              </label>
              <input
                id="input-insumo-precio"
                type="number"
                step="any"
                min="0"
                value={precio}
                onChange={(e) => setPrecio(e.target.value === '' ? '' : Number(e.target.value))}
                placeholder="5000"
                className="w-full px-3 py-2 text-sm rounded-lg border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-stone-700 mb-1">
                Rendimiento (%)
              </label>
              <input
                id="input-insumo-rendimiento"
                type="number"
                step="1"
                min="1"
                max="200"
                value={rendimiento}
                onChange={(e) => setRendimiento(e.target.value === '' ? '' : Number(e.target.value))}
                placeholder="100"
                className="w-full px-3 py-2 text-sm rounded-lg border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
              />
              <span className="text-[10px] text-stone-400">Normalmente 100%</span>
            </div>
          </div>

          {/* Unit price calculation preview */}
          <div className="bg-stone-50 p-3 rounded-xl border border-stone-200 text-xs flex justify-between items-center">
            <span className="text-stone-600">Precio Unitario Calculado:</span>
            <span className="font-semibold text-orange-700">
              ${calculatedUnitPrice.toFixed(4)} / {unidad}
            </span>
          </div>

          <div className="flex items-center justify-end gap-2 pt-2 border-t border-stone-100">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-xs font-medium text-stone-700 hover:bg-stone-100 rounded-lg transition-colors cursor-pointer"
            >
              Cancelar
            </button>
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium bg-orange-600 hover:bg-orange-700 text-white rounded-lg transition-colors shadow-xs cursor-pointer"
            >
              <Check className="w-3.5 h-3.5" />
              <span>{initialData ? 'Guardar Cambios' : 'Crear Insumo'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
