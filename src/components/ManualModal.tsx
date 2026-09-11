import React from 'react';
import { X, BookOpen, DollarSign, ChefHat, Calculator, HelpCircle, Layers } from 'lucide-react';

interface ManualModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const ManualModal: React.FC<ManualModalProps> = ({ isOpen, onClose }) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4 overflow-y-auto">
      <div className="bg-white rounded-2xl shadow-2xl border border-stone-200 w-full max-w-3xl my-8 overflow-hidden animate-in fade-in zoom-in-95 duration-150 max-h-[90vh] flex flex-col">
        {/* Modal Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-stone-200 bg-stone-50 shrink-0">
          <div className="flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-orange-600" />
            <h3 className="font-bold text-stone-900 text-base">
              Manual de Usuario - iRecipe
            </h3>
          </div>
          <button
            onClick={onClose}
            className="text-stone-400 hover:text-stone-600 p-1 rounded-lg hover:bg-stone-200 transition-colors cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 overflow-y-auto space-y-6 text-stone-700 text-xs sm:text-sm leading-relaxed">
          {/* Intro */}
          <section className="space-y-2">
            <h4 className="text-base font-bold text-stone-900 flex items-center gap-2 border-b border-stone-200 pb-2">
              <ChefHat className="w-4 h-4 text-orange-600" />
              1. Introducción a iRecipe
            </h4>
            <p>
              <strong>iRecipe</strong> es una herramienta especializada para reposteros, pasteleros y negocios gastronómicos que permite gestionar insumos, estandarizar recetas y calcular con precisión matemática los costos de producción y precios de venta recomendados.
            </p>
          </section>

          {/* Module 1: Precios */}
          <section className="space-y-2">
            <h4 className="text-base font-bold text-stone-900 flex items-center gap-2 border-b border-stone-200 pb-2">
              <DollarSign className="w-4 h-4 text-orange-600" />
              2. Tabla de Precios (Insumos Maestros)
            </h4>
            <p>
              Aquí se administra el catálogo de materias primas con su precio de compra y contenido neto del empaque:
            </p>
            <ul className="list-disc pl-5 space-y-1 text-xs">
              <li><strong>Contenido Neto:</strong> Cantidad total del empaque tal como se adquiere (ej. 1000 Gr de harina, 500 Ml de leche).</li>
              <li><strong>Rendimiento (%):</strong> Porcentaje útil del insumo tras merma o limpieza (ej. 100% para harina, 85% para frutas peladas).</li>
              <li><strong>Precio Unitario:</strong> Se calcula automáticamente dividiendo el precio de compra entre el contenido neto.</li>
              <li><strong>Exportar CSV:</strong> Permite descargar el inventario completo en formato Excel/CSV.</li>
            </ul>
          </section>

          {/* Module 2: Recetas */}
          <section className="space-y-2">
            <h4 className="text-base font-bold text-stone-900 flex items-center gap-2 border-b border-stone-200 pb-2">
              <Layers className="w-4 h-4 text-orange-600" />
              3. Receta Estándar (Estandarización)
            </h4>
            <p>
              Permite estructurar cada receta con sus porciones, tiempos y lista de ingredientes:
            </p>
            <ul className="list-disc pl-5 space-y-1 text-xs">
              <li><strong>Seleccionar Insumo y Cantidad:</strong> Elija cualquier ingrediente del catálogo y la cantidad requerida en la preparación.</li>
              <li><strong>Fórmula de Costo:</strong> <code>Costo = (Cantidad × Precio Unitario) × (100 ÷ Rendimiento %)</code></li>
              <li><strong>Costo por Porción:</strong> Se calcula dividiendo el costo total de ingredientes entre las porciones esperadas.</li>
              <li><strong>Duplicar Receta:</strong> Puede clonar recetas para crear variaciones fácilmente.</li>
            </ul>
          </section>

          {/* Module 3: Costos de Produccion */}
          <section className="space-y-2">
            <h4 className="text-base font-bold text-stone-900 flex items-center gap-2 border-b border-stone-200 pb-2">
              <Calculator className="w-4 h-4 text-orange-600" />
              4. Costos de Producción y Precios de Venta
            </h4>
            <p>
              Calcula el costo real unitario incluyendo mano de obra y costos fijos de tu taller o cocina:
            </p>
            <div className="bg-stone-50 p-4 rounded-xl border border-stone-200 space-y-2 text-xs">
              <p><strong>Fórmulas empleadas:</strong></p>
              <ul className="list-disc pl-5 space-y-1">
                <li><code>Minutos Laborables = Días laborables × 24 horas × 60 min</code></li>
                <li><code>Costo Mano de Obra = (Sueldo Mensual ÷ Minutos Laborables) × Tiempo Total (prep + cocción)</code></li>
                <li><code>Costo Servicios = (Servicios Mensuales ÷ Minutos Laborables) × Tiempo Total</code></li>
                <li><code>Costo Total = Ingredientes + Mano de Obra + Servicios + Costos Indirectos (Empaque)</code></li>
                <li><code>Precio de Venta Sugerido = Costo Total ÷ (1 - Margen de Utilidad %)</code></li>
              </ul>
            </div>
          </section>

          {/* Storage note */}
          <section className="p-4 rounded-xl bg-orange-50/60 border border-orange-200 text-xs text-orange-900 space-y-1">
            <p className="font-semibold flex items-center gap-1.5">
              <HelpCircle className="w-4 h-4 text-orange-600" />
              Almacenamiento Local Seguro
            </p>
            <p>
              Todos los cambios en insumos, recetas y parámetros se guardan automáticamente en tu navegador. Puedes restaurar los datos iniciales de repostería colombiana en cualquier momento haciendo clic en el botón de recarga circular en el encabezado.
            </p>
          </section>
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3 border-t border-stone-200 bg-stone-50 flex justify-end shrink-0">
          <button
            onClick={onClose}
            className="px-4 py-2 text-xs font-semibold bg-stone-900 hover:bg-stone-800 text-white rounded-xl transition-colors cursor-pointer"
          >
            Entendido
          </button>
        </div>
      </div>
    </div>
  );
};
