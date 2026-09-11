import React, { useState } from 'react';
import { X, Lock, User as UserIcon, Check, AlertCircle } from 'lucide-react';
import { User } from '../types';

interface LoginModalProps {
  isOpen: boolean;
  onClose: () => void;
  currentUser: User | null;
  onLogin: (user: User) => void;
  onLogout: () => void;
}

const REGISTERED_USERS: Record<string, { pass: string; name: string; role: 'admin' | 'usuario' }> = {
  admin: { pass: 'Admin123', name: 'Administrador del Sistema', role: 'admin' },
  usuario: { pass: 'usuario', name: 'Usuario Estándar', role: 'usuario' },
  dpalomino: { pass: '1122334455', name: 'D. Palomino', role: 'admin' },
};

export const LoginModal: React.FC<LoginModalProps> = ({
  isOpen,
  onClose,
  currentUser,
  onLogin,
  onLogout,
}) => {
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('Admin123');
  const [error, setError] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const cleanUser = username.trim().toLowerCase();
    const account = REGISTERED_USERS[cleanUser];

    if (account && account.pass === password) {
      onLogin({
        username: cleanUser,
        name: account.name,
        role: account.role,
      });
      setError(null);
      onClose();
    } else {
      setError('Credenciales inválidas. Compruebe el usuario o contraseña.');
    }
  };

  const handleQuickSelect = (u: string) => {
    const acc = REGISTERED_USERS[u];
    if (acc) {
      setUsername(u);
      setPassword(acc.pass);
      setError(null);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-xs p-4">
      <div className="bg-white rounded-2xl shadow-xl border border-stone-200 max-w-sm w-full overflow-hidden animate-in fade-in zoom-in-95 duration-150">
        <div className="flex items-center justify-between px-6 py-4 border-b border-stone-100 bg-stone-50">
          <div className="flex items-center gap-2">
            <Lock className="w-4 h-4 text-orange-600" />
            <h3 className="font-semibold text-stone-900 text-sm">
              {currentUser ? 'Cuenta de Usuario' : 'Acceso a iRecipe'}
            </h3>
          </div>
          <button
            onClick={onClose}
            className="text-stone-400 hover:text-stone-600 p-1 rounded-lg hover:bg-stone-200 transition-colors cursor-pointer"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-6 space-y-4">
          {currentUser ? (
            <div className="space-y-4 text-center">
              <div className="w-14 h-14 bg-orange-100 text-orange-700 rounded-full flex items-center justify-center mx-auto">
                <UserIcon className="w-7 h-7" />
              </div>
              <div>
                <h4 className="font-bold text-stone-900 text-base">{currentUser.name}</h4>
                <p className="text-xs text-stone-500">@{currentUser.username} • Rol: {currentUser.role}</p>
              </div>
              <div className="p-3 bg-emerald-50 text-emerald-800 text-xs rounded-xl border border-emerald-200 font-medium">
                Sesión activa en el sistema. Tienes acceso completo a insumos, recetas y costos.
              </div>
              <div className="flex gap-2 justify-center pt-2">
                <button
                  onClick={onLogout}
                  className="px-4 py-2 text-xs font-semibold text-red-600 border border-red-200 hover:bg-red-50 rounded-xl transition-colors cursor-pointer"
                >
                  Cerrar Sesión
                </button>
                <button
                  onClick={onClose}
                  className="px-4 py-2 text-xs font-semibold bg-stone-900 text-white hover:bg-stone-800 rounded-xl transition-colors cursor-pointer"
                >
                  Continuar
                </button>
              </div>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-3.5">
              <p className="text-xs text-stone-500">
                Ingrese sus credenciales para acceder al sistema:
              </p>

              {error && (
                <div className="p-2.5 bg-red-50 text-red-700 text-xs rounded-lg flex items-center gap-1.5 border border-red-200">
                  <AlertCircle className="w-4 h-4 shrink-0" />
                  <span>{error}</span>
                </div>
              )}

              <div>
                <label className="block text-xs font-semibold text-stone-700 mb-1">
                  Usuario:
                </label>
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-lg border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-stone-700 mb-1">
                  Contraseña:
                </label>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-lg border border-stone-300 focus:outline-hidden focus:ring-2 focus:ring-orange-500"
                  required
                />
              </div>

              {/* Quick Select Buttons */}
              <div className="pt-1">
                <span className="text-[10px] text-stone-400 block mb-1.5 font-medium">Usuarios registrados:</span>
                <div className="flex flex-wrap gap-1.5">
                  {Object.keys(REGISTERED_USERS).map((u) => (
                    <button
                      key={u}
                      type="button"
                      onClick={() => handleQuickSelect(u)}
                      className={`text-[11px] px-2.5 py-1 rounded-md border transition-colors cursor-pointer ${
                        username === u
                          ? 'bg-orange-50 text-orange-800 border-orange-300 font-semibold'
                          : 'bg-stone-50 text-stone-600 border-stone-200 hover:bg-stone-100'
                      }`}
                    >
                      {u}
                    </button>
                  ))}
                </div>
              </div>

              <div className="flex items-center justify-end gap-2 pt-3 border-t border-stone-100">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-3.5 py-1.5 text-xs text-stone-600 hover:bg-stone-100 rounded-lg transition-colors cursor-pointer"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="inline-flex items-center gap-1.5 px-4 py-1.5 text-xs font-semibold bg-orange-600 hover:bg-orange-700 text-white rounded-lg transition-colors shadow-xs cursor-pointer"
                >
                  <Check className="w-3.5 h-3.5" />
                  <span>Iniciar Sesión</span>
                </button>
              </div>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};
