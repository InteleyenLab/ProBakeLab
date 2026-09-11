export interface Insumo {
  id: number;
  nombre: string;
  contenido_neto: number;
  unidad: string;
  precio: number;
  fecha_actualizacion: string;
  rendimiento: number; // Percentage, e.g. 100 for 100%
}

export interface IngredienteReceta {
  id: string; // Unique id in recipe
  insumo_id: number;
  cantidad: number;
}

export interface IngredienteDetalle {
  id: string;
  insumo_id: number;
  nombre: string;
  cantidad: number;
  unidad: string;
  contenido_neto: number;
  precio_insumo: number;
  rendimiento: number;
  precio_unitario: number; // precio / contenido_neto
  costo: number; // (cantidad * precio_unitario) * (100 / rendimiento)
}

export interface Receta {
  id: number;
  nombre: string;
  porciones: number;
  categoria: string;
  tiempo_preparacion: number; // minutes
  tiempo_coccion: number; // minutes
  dificultad: 'Fácil' | 'Intermedio' | 'Difícil' | 'Profesional';
  margen_sugerido: number; // Percentage (e.g. 30%)
  ingredientes: IngredienteReceta[];
}

export interface ParametrosProduccion {
  sueldo_mensual: number; // Default 1400000 COP
  dias_laborables: number; // Default 30
  costo_servicios: number; // Default 500000 COP
  costo_indirecto: number; // Default 2000 COP
  factor_rendimiento: number; // Default 1.0
  margen_utilidad: number; // Default 30%
}

export interface ResultadoCostos {
  costo_ingredientes_total: number;
  costo_ingredientes_unidad: number;
  costo_mano_obra: number;
  costo_servicios_unidad: number;
  costos_indirectos: number;
  costo_total_unidad: number;
  valor_margen: number;
  precio_venta: number;
  porciones_ajustadas: number;
  costo_por_porcion: number;
  tiempo_total: number;
  costo_minuto_mo: number;
  costo_minuto_serv: number;
}

export interface User {
  username: string;
  name: string;
  role: 'admin' | 'usuario';
}
