import React, { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { PreciosTab } from './components/PreciosTab';
import { RecetaTab } from './components/RecetaTab';
import { CostosTab } from './components/CostosTab';
import { ManualModal } from './components/ManualModal';
import { LoginModal } from './components/LoginModal';
import { Insumo, Receta, ParametrosProduccion, User } from './types';
import {
  INITIAL_INSUMOS,
  INITIAL_RECETAS,
  DEFAULT_PARAMETROS_PRODUCCION,
} from './data/initialData';

const STORAGE_KEY_INSUMOS = 'irecipe_v1_insumos';
const STORAGE_KEY_RECETAS = 'irecipe_v1_recetas';
const STORAGE_KEY_PARAMS = 'irecipe_v1_parametros';
const STORAGE_KEY_USER = 'irecipe_v1_user';

export function App() {
  const [activeTab, setActiveTab] = useState<'precios' | 'recetas' | 'costos'>('precios');
  const [selectedRecetaId, setSelectedRecetaId] = useState<number>(1);

  // Insumos State
  const [insumos, setInsumos] = useState<Insumo[]>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY_INSUMOS);
      if (saved) return JSON.parse(saved);
    } catch (e) {
      console.error('Error loading insumos from localStorage', e);
    }
    return INITIAL_INSUMOS;
  });

  // Recetas State
  const [recetas, setRecetas] = useState<Receta[]>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY_RECETAS);
      if (saved) return JSON.parse(saved);
    } catch (e) {
      console.error('Error loading recetas from localStorage', e);
    }
    return INITIAL_RECETAS;
  });

  // Parametros State
  const [parametros, setParametros] = useState<ParametrosProduccion>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY_PARAMS);
      if (saved) return JSON.parse(saved);
    } catch (e) {
      console.error('Error loading parametros from localStorage', e);
    }
    return DEFAULT_PARAMETROS_PRODUCCION;
  });

  // User State
  const [currentUser, setCurrentUser] = useState<User | null>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY_USER);
      if (saved) return JSON.parse(saved);
    } catch (e) {
      console.error('Error loading user from localStorage', e);
    }
    return {
      username: 'admin',
      name: 'Administrador del Sistema',
      role: 'admin',
    };
  });

  // Modals
  const [isManualOpen, setIsManualOpen] = useState(false);
  const [isLoginOpen, setIsLoginOpen] = useState(false);

  // Save to localStorage when state changes
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY_INSUMOS, JSON.stringify(insumos));
    } catch (e) {
      console.error('Failed to save insumos', e);
    }
  }, [insumos]);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY_RECETAS, JSON.stringify(recetas));
    } catch (e) {
      console.error('Failed to save recetas', e);
    }
  }, [recetas]);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY_PARAMS, JSON.stringify(parametros));
    } catch (e) {
      console.error('Failed to save parametros', e);
    }
  }, [parametros]);

  useEffect(() => {
    try {
      if (currentUser) {
        localStorage.setItem(STORAGE_KEY_USER, JSON.stringify(currentUser));
      } else {
        localStorage.removeItem(STORAGE_KEY_USER);
      }
    } catch (e) {
      console.error('Failed to save user', e);
    }
  }, [currentUser]);

  // Handlers for Insumos
  const handleAddInsumo = (newInsumo: Omit<Insumo, 'id'>) => {
    const nextId = insumos.length > 0 ? Math.max(...insumos.map((i) => i.id)) + 1 : 1;
    const item: Insumo = { ...newInsumo, id: nextId };
    setInsumos([item, ...insumos]);
  };

  const handleUpdateInsumo = (updated: Insumo) => {
    setInsumos(insumos.map((i) => (i.id === updated.id ? updated : i)));
  };

  const handleDeleteInsumo = (id: number) => {
    setInsumos(insumos.filter((i) => i.id !== id));
  };

  // Handlers for Recetas
  const handleSaveReceta = (receta: Receta) => {
    const exists = recetas.some((r) => r.id === receta.id);
    if (exists) {
      setRecetas(recetas.map((r) => (r.id === receta.id ? receta : r)));
    } else {
      setRecetas([...recetas, receta]);
    }
    setSelectedRecetaId(receta.id);
  };

  const handleDeleteReceta = (id: number) => {
    setRecetas(recetas.filter((r) => r.id !== id));
    if (selectedRecetaId === id) {
      const remaining = recetas.filter((r) => r.id !== id);
      if (remaining.length > 0) {
        setSelectedRecetaId(remaining[0].id);
      }
    }
  };

  // Reset to default data
  const handleResetData = () => {
    if (window.confirm('¿Desea restaurar la base de datos de insumos y recetas predeterminadas?')) {
      setInsumos(INITIAL_INSUMOS);
      setRecetas(INITIAL_RECETAS);
      setParametros(DEFAULT_PARAMETROS_PRODUCCION);
      setSelectedRecetaId(1);
    }
  };

  return (
    <div className="min-h-screen bg-stone-100/60 flex flex-col font-sans text-stone-900 selection:bg-orange-500 selection:text-white">
      {/* App Header */}
      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        currentUser={currentUser}
        onOpenLogin={() => setIsLoginOpen(true)}
        onOpenManual={() => setIsManualOpen(true)}
        onResetData={handleResetData}
        insumosCount={insumos.length}
        recetasCount={recetas.length}
      />

      {/* Main View Body */}
      <main className="flex-1 pb-16">
        {activeTab === 'precios' && (
          <PreciosTab
            insumos={insumos}
            onAddInsumo={handleAddInsumo}
            onUpdateInsumo={handleUpdateInsumo}
            onDeleteInsumo={handleDeleteInsumo}
          />
        )}

        {activeTab === 'recetas' && (
          <RecetaTab
            recetas={recetas}
            insumos={insumos}
            onSaveReceta={handleSaveReceta}
            onDeleteReceta={handleDeleteReceta}
            selectedRecetaId={selectedRecetaId}
            onSelectRecetaId={setSelectedRecetaId}
          />
        )}

        {activeTab === 'costos' && (
          <CostosTab
            recetas={recetas}
            insumos={insumos}
            parametros={parametros}
            onUpdateParametros={setParametros}
            selectedRecetaId={selectedRecetaId}
            onSelectRecetaId={setSelectedRecetaId}
          />
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-stone-200 py-4 px-6 text-center text-xs text-stone-400">
        <p>
          iRecipe v1.0 • Sistema de Gestión de Costos y Recetas de Repostería • Compatible con Web & Móvil
        </p>
      </footer>

      {/* Modals */}
      <ManualModal isOpen={isManualOpen} onClose={() => setIsManualOpen(false)} />
      <LoginModal
        isOpen={isLoginOpen}
        onClose={() => setIsLoginOpen(false)}
        currentUser={currentUser}
        onLogin={setCurrentUser}
        onLogout={() => setCurrentUser(null)}
      />
    </div>
  );
}

export default App;
