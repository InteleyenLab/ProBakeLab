import React from 'react';
import { ChefHat, Database, HelpCircle, User as UserIcon, RotateCcw } from 'lucide-react';
import { User } from '../types';

interface HeaderProps {
  activeTab: 'precios' | 'recetas' | 'costos';
  setActiveTab: (tab: 'precios' | 'recetas' | 'costos') => void;
  currentUser: User | null;
  onOpenLogin: () => void;
  onOpenManual: () => void;
  onResetData: () => void;
  insumosCount: number;
  recetasCount: number;
}

export const Header: React.FC<HeaderProps> = ({
  activeTab,
  setActiveTab,
  currentUser,
  onOpenLogin,
  onOpenManual,
  onResetData,
  insumosCount,
  recetasCount,
}) => {
  return (
    <header className="bg-white border-b border-stone-200 sticky top-0 z-30 shadow-xs">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Brand */}
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-amber-600 to-orange-500 flex items-center justify-center text-white shadow-sm">
              <ChefHat className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-xl font-bold tracking-tight text-stone-900">iRecipe</span>
                <span className="text-xs px-2 py-0.5 font-medium rounded-full bg-orange-100 text-orange-800">
                  v1.0
                </span>
              </div>
              <p className="text-xs text-stone-500 hidden sm:block">
                Costos de Producción & Recetas de Repostería
              </p>
            </div>
          </div>

          {/* Navigation Tabs */}
          <nav className="flex items-center gap-1 bg-stone-100 p-1 rounded-xl">
            <button
              id="tab-precios"
              onClick={() => setActiveTab('precios')}
              className={`px-3 sm:px-4 py-1.5 rounded-lg text-xs sm:text-sm font-medium transition-all cursor-pointer ${
                activeTab === 'precios'
                  ? 'bg-white text-stone-900 shadow-xs'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              Tabla de Precios
              <span className="ml-1.5 text-xs px-1.5 py-0.2 bg-stone-200 text-stone-700 rounded-full font-semibold">
                {insumosCount}
              </span>
            </button>

            <button
              id="tab-recetas"
              onClick={() => setActiveTab('recetas')}
              className={`px-3 sm:px-4 py-1.5 rounded-lg text-xs sm:text-sm font-medium transition-all cursor-pointer ${
                activeTab === 'recetas'
                  ? 'bg-white text-stone-900 shadow-xs'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              Receta Estándar
              <span className="ml-1.5 text-xs px-1.5 py-0.2 bg-stone-200 text-stone-700 rounded-full font-semibold">
                {recetasCount}
              </span>
            </button>

            <button
              id="tab-costos"
              onClick={() => setActiveTab('costos')}
              className={`px-3 sm:px-4 py-1.5 rounded-lg text-xs sm:text-sm font-medium transition-all cursor-pointer ${
                activeTab === 'costos'
                  ? 'bg-white text-stone-900 shadow-xs'
                  : 'text-stone-600 hover:text-stone-900'
              }`}
            >
              Costos de Producción
            </button>
          </nav>

          {/* User & Help Actions */}
          <div className="flex items-center gap-2">
            <button
              id="btn-manual"
              onClick={onOpenManual}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium text-stone-700 hover:text-stone-900 hover:bg-stone-100 rounded-lg transition-colors cursor-pointer"
              title="Manual de Usuario"
            >
              <HelpCircle className="w-4 h-4 text-orange-600" />
              <span className="hidden md:inline">Manual</span>
            </button>

            <button
              id="btn-reset-data"
              onClick={onResetData}
              className="p-1.5 text-stone-500 hover:text-stone-800 hover:bg-stone-100 rounded-lg transition-colors cursor-pointer"
              title="Restaurar base de datos inicial"
            >
              <RotateCcw className="w-4 h-4" />
            </button>

            <button
              id="btn-user-auth"
              onClick={onOpenLogin}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-stone-100 hover:bg-stone-200 text-stone-800 rounded-lg transition-colors cursor-pointer"
            >
              <UserIcon className="w-3.5 h-3.5 text-stone-600" />
              <span className="font-semibold">{currentUser ? currentUser.username : 'Usuario'}</span>
            </button>
          </div>
        </div>
      </div>
    </header>
  );
};
