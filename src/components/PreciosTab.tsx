import React, { useState, useMemo } from 'react';
import { Plus, Search, Trash2, Edit2, Download, ArrowUpDown, Filter, Sparkles } from 'lucide-react';
import { Insumo } from '../types';
import { formatPrecio } from '../utils/formatters';
import { InsumoModal } from './InsumoModal';

interface PreciosTabProps {
  insumos: Insumo[];
  onAddInsumo: (insumo: Omit<Insumo, 'id'>) => void;
  onUpdateInsumo: (insumo: Insumo) => void;
  onDeleteInsumo: (id: number) => void;
}

export const PreciosTab: React.FC<PreciosTabProps> = ({
  insumos,
  onAddInsumo,
  onUpdateInsumo,
  onDeleteInsumo,
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [unitFilter, setUnitFilter] = useState('ALL');
  const [sortField, setSortField] = useState<'id' | 'nombre' | 'precio' | 'rendimiento'>('nombre');
  const [sortAsc, setSortAsc] = useState(true);

  const [modalOpen, setModalOpen] = useState(false);
  const [editingInsumo, setEditingInsumo] = useState<Insumo | null>(null);
  const [insumoToDelete, setInsumoToDelete] = useState<Insumo | null>(null);

  // Filter & Sort
  const filteredInsumos = useMemo(() => {
    return insumos
      .filter((item) => {
        const matchesSearch = item.nombre.toLowerCase().includes(searchTerm.toLowerCase());
        const matchesUnit = unitFilter === 'ALL' || item.unidad === unitFilter;
        return matchesSearch && matchesUnit;
      })
      .sort((a, b) => {
        let valA: any = a[sortField];
        let valB: any = b[sortField];
        if (typeof valA === 'string') {
          valA = valA.toLowerCase();
          valB = valB.toLowerCase();
        }
        if (valA < valB) return sortAsc ? -1 : 1;
        if (valA > valB) return sortAsc ? 1 : -1;
        return 0;
      });
  }, [insumos, searchTerm, unitFilter, sortField, sortAsc]);

  // Unique units for filter
  const uniqueUnits = useMemo(() => {
    const set = new Set<string>();
    insumos.forEach((item) => {
      if (item.unidad) set.add(item.unidad);
    });
    return Array.from(set).sort();
  }, [insumos]);

  const handleSort = (field: 'id' | 'nombre' | 'precio' | 'rendimiento') => {
    if (sortField === field) {
      setSortAsc(!sortAsc);
    } else {
      setSortField(field);
      setSortAsc(true);
    }
  };

  const handleExportCSV = () => {
    const headers = ['ID', 'Nombre', 'Contenido Neto', 'Unidad', 'Precio (COP)', 'Rendimiento (%)', 'Precio Unitario', 'Fecha Act.'];
    const rows = filteredInsumos.map((i) => [
      i.id.toString().padStart(4, '0'),
      `"${i.nombre.replace(/"/g, '""')}"`,
      i.contenido_neto,
      i.unidad,
      i.precio,
      i.rendimiento ?? 100,
      (i.precio / (i.contenido_neto || 1)).toFixed(4),
      i.fecha_actualizacion || '',
    ]);

    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map((e) => e.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `iRecipe_Insumos_${new Date().toISOString().split('T')[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      {/* Top Header & Metrics Bar */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold tracking-tight text-stone-900">
            Tabla de Precios de Insumos
          </h2>
          <p className="text-sm text-stone-500 mt-0.5">
            Catálogo maestro de materias primas, contenido neto, rendimiento y costos de compra
          </p>
        </div>

        <div className="flex items-center gap-2.5 w-full sm:w-auto">
          <button
            id="btn-export-csv"
            onClick={handleExportCSV}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium border border-stone-300 bg-white hover:bg-stone-50 text-stone-700 rounded-xl transition-colors cursor-pointer"
          >
            <Download className="w-4 h-4 text-stone-500" />
            <span>Exportar CSV</span>
          </button>

          <button
            id="btn-add-insumo"
            onClick={() => {
              setEditingInsumo(null);
              setModalOpen(true);
            }}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-semibold bg-orange-600 hover:bg-orange-700 text-white rounded-xl transition-all shadow-xs cursor-pointer"
          >
            <Plus className="w-4 h-4" />
            <span>Agregar Insumo</span>
          </button>
        </div>
      </div>

      {/* Quick Summary Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="bg-white p-4 rounded-xl border border-stone-200 shadow-2xs">
          <span className="text-xs font-medium text-stone-500">Total Insumos</span>
          <p className="text-xl font-bold text-stone-900 mt-1">{insumos.length}</p>
        </div>
        <div className="bg-white p-4 rounded-xl border border-stone-200 shadow-2xs">
          <span className="text-xs font-medium text-stone-500">Insumos Filtrados</span>
          <p className="text-xl font-bold text-orange-600 mt-1">{filteredInsumos.length}</p>
        </div>
        <div className="bg-white p-4 rounded-xl border border-stone-200 shadow-2xs">
          <span className="text-xs font-medium text-stone-500">Unidades Distintas</span>
          <p className="text-xl font-bold text-stone-900 mt-1">{uniqueUnits.length}</p>
        </div>
        <div className="bg-white p-4 rounded-xl border border-stone-200 shadow-2xs">
          <span className="text-xs font-medium text-stone-500">Rendimiento Promedio</span>
          <p className="text-xl font-bold text-stone-900 mt-1">
            {insumos.length > 0
              ? (insumos.reduce((acc, cur) => acc + (cur.rendimiento ?? 100), 0) / insumos.length).toFixed(1) + '%'
              : '100%'}
          </p>
        </div>
      </div>

      {/* Search and Filters Bar */}
      <div className="bg-white p-4 rounded-2xl border border-stone-200 shadow-2xs flex flex-col md:flex-row items-center gap-3 justify-between">
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-stone-400" />
          <input
            id="search-insumos"
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Buscar por nombre de insumo..."
            className="w-full pl-9 pr-4 py-2 text-xs rounded-xl border border-stone-200 focus:outline-hidden focus:ring-2 focus:ring-orange-500 bg-stone-50/50"
          />
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto justify-end">
          <div className="flex items-center gap-1.5 text-xs text-stone-600">
            <Filter className="w-3.5 h-3.5 text-stone-400" />
            <span>Unidad:</span>
            <select
              id="filter-unidad"
              value={unitFilter}
              onChange={(e) => setUnitFilter(e.target.value)}
              className="px-2.5 py-1.5 text-xs rounded-lg border border-stone-200 bg-white focus:outline-hidden focus:ring-2 focus:ring-orange-500"
            >
              <option value="ALL">Todas las unidades</option>
              {uniqueUnits.map((u) => (
                <option key={u} value={u}>
                  {u}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Insumos Table */}
      <div className="bg-white rounded-2xl border border-stone-200 shadow-2xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-stone-700">
            <thead className="bg-stone-50 border-b border-stone-200 text-stone-600 font-semibold uppercase tracking-wider text-[11px]">
              <tr>
                <th
                  className="py-3.5 px-4 cursor-pointer hover:bg-stone-100 transition-colors w-20"
                  onClick={() => handleSort('id')}
                >
                  <div className="flex items-center gap-1">
                    <span>ID</span>
                    <ArrowUpDown className="w-3 h-3 text-stone-400" />
                  </div>
                </th>
                <th
                  className="py-3.5 px-4 cursor-pointer hover:bg-stone-100 transition-colors"
                  onClick={() => handleSort('nombre')}
                >
                  <div className="flex items-center gap-1">
                    <span>Insumo</span>
                    <ArrowUpDown className="w-3 h-3 text-stone-400" />
                  </div>
                </th>
                <th className="py-3.5 px-4 text-right">Contenido Neto</th>
                <th className="py-3.5 px-4 text-center">Unidad</th>
                <th
                  className="py-3.5 px-4 text-center cursor-pointer hover:bg-stone-100 transition-colors"
                  onClick={() => handleSort('rendimiento')}
                >
                  <div className="flex items-center justify-center gap-1">
                    <span>Rendimiento</span>
                    <ArrowUpDown className="w-3 h-3 text-stone-400" />
                  </div>
                </th>
                <th
                  className="py-3.5 px-4 text-right cursor-pointer hover:bg-stone-100 transition-colors"
                  onClick={() => handleSort('precio')}
                >
                  <div className="flex items-center justify-end gap-1">
                    <span>Precio ($ COP)</span>
                    <ArrowUpDown className="w-3 h-3 text-stone-400" />
                  </div>
                </th>
                <th className="py-3.5 px-4 text-right">Precio Unitario</th>
                <th className="py-3.5 px-4 text-center">Fecha Act.</th>
                <th className="py-3.5 px-4 text-center w-24">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-stone-100">
              {filteredInsumos.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-12 text-center text-stone-400">
                    No se encontraron insumos que coincidan con la búsqueda.
                  </td>
                </tr>
              ) : (
                filteredInsumos.map((insumo, index) => {
                  const precioUnitario =
                    insumo.contenido_neto > 0 ? insumo.precio / insumo.contenido_neto : 0;
                  const isEven = index % 2 === 0;

                  return (
                    <tr
                      key={insumo.id}
                      className={`hover:bg-orange-50/40 transition-colors ${
                        isEven ? 'bg-white' : 'bg-stone-50/40'
                      }`}
                    >
                      <td className="py-3 px-4 font-mono text-stone-500 font-medium">
                        {insumo.id.toString().padStart(4, '0')}
                      </td>
                      <td className="py-3 px-4 font-semibold text-stone-900">
                        {insumo.nombre}
                      </td>
                      <td className="py-3 px-4 text-right font-medium">
                        {insumo.contenido_neto.toLocaleString('es-CO')}
                      </td>
                      <td className="py-3 px-4 text-center">
                        <span className="inline-block px-2 py-0.5 rounded-md bg-stone-100 text-stone-700 font-medium text-[11px]">
                          {insumo.unidad}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        <span
                          className={`inline-block px-2 py-0.5 rounded-full font-semibold text-[11px] ${
                            (insumo.rendimiento ?? 100) >= 100
                              ? 'bg-emerald-50 text-emerald-700'
                              : 'bg-amber-50 text-amber-700'
                          }`}
                        >
                          {insumo.rendimiento ?? 100}%
                        </span>
                      </td>
                      <td className="py-3 px-4 text-right font-semibold text-stone-900">
                        {formatPrecio(insumo.precio)}
                      </td>
                      <td className="py-3 px-4 text-right text-orange-700 font-semibold font-mono">
                        ${precioUnitario.toFixed(4)} <span className="text-[10px] text-stone-400">/{insumo.unidad}</span>
                      </td>
                      <td className="py-3 px-4 text-center text-stone-400 text-[11px]">
                        {insumo.fecha_actualizacion || '—'}
                      </td>
                      <td className="py-3 px-4 text-center">
                        <div className="flex items-center justify-center gap-1">
                          <button
                            onClick={() => {
                              setEditingInsumo(insumo);
                              setModalOpen(true);
                            }}
                            className="p-1 text-stone-400 hover:text-stone-800 hover:bg-stone-100 rounded-md transition-colors cursor-pointer"
                            title="Editar insumo"
                          >
                            <Edit2 className="w-3.5 h-3.5" />
                          </button>
                          <button
                            onClick={() => setInsumoToDelete(insumo)}
                            className="p-1 text-stone-400 hover:text-red-600 hover:bg-red-50 rounded-md transition-colors cursor-pointer"
                            title="Eliminar insumo"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        <div className="px-4 py-3 bg-stone-50 border-t border-stone-200 text-xs text-stone-500 flex items-center justify-between">
          <span>Mostrando {filteredInsumos.length} de {insumos.length} insumos</span>
          <span className="text-[11px] text-stone-400">Precios expresados en Pesos Colombianos (COP)</span>
        </div>
      </div>

      {/* Modal Add/Edit */}
      <InsumoModal
        isOpen={modalOpen}
        onClose={() => {
          setModalOpen(false);
          setEditingInsumo(null);
        }}
        onSave={(data) => {
          if ('id' in data) {
            onUpdateInsumo(data as Insumo);
          } else {
            onAddInsumo(data);
          }
        }}
        initialData={editingInsumo}
      />

      {/* Modal Confirm Delete */}
      {insumoToDelete && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-xs p-4">
          <div className="bg-white rounded-2xl shadow-xl border border-stone-200 max-w-sm w-full p-6 animate-in fade-in zoom-in-95 duration-150">
            <h3 className="text-base font-bold text-stone-900">¿Eliminar Insumo?</h3>
            <p className="text-xs text-stone-500 mt-2">
              ¿Estás seguro de que deseas eliminar <span className="font-semibold text-stone-800">"{insumoToDelete.nombre}"</span>? Esta acción no se puede deshacer.
            </p>
            <div className="flex items-center justify-end gap-2 mt-6">
              <button
                onClick={() => setInsumoToDelete(null)}
                className="px-3.5 py-1.5 text-xs font-medium text-stone-600 hover:bg-stone-100 rounded-lg transition-colors cursor-pointer"
              >
                Cancelar
              </button>
              <button
                onClick={() => {
                  onDeleteInsumo(insumoToDelete.id);
                  setInsumoToDelete(null);
                }}
                className="px-3.5 py-1.5 text-xs font-semibold bg-red-600 hover:bg-red-700 text-white rounded-lg transition-colors cursor-pointer shadow-xs"
              >
                Eliminar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
