import { Insumo, Receta, ParametrosProduccion } from '../types';

export const UNIDADES_ESTANDAR = [
  'Kg', 'Gr', 'Lb', 'Oz',
  'Lt', 'Ml', 'Taza', 'cucharada', 'tsp',
  'pza', 'unidad', 'paquete',
  'manojo', 'rama', 'rebanada'
];

export const CATEGORIAS_POSTRES = [
  'Pastel',
  'Torta',
  'Galletas',
  'Helado',
  'Mousse',
  'Flan',
  'Pay',
  'Brownie',
  'Cheesecake',
  'Cupcake',
  'Pastelillo',
  'Gelatina',
  'Pudín',
  'Profiteroles',
  'Macarons'
];

export const NIVELES_DIFICULTAD = ['Fácil', 'Intermedio', 'Difícil', 'Profesional'] as const;

export const DEFAULT_PARAMETROS_PRODUCCION: ParametrosProduccion = {
  sueldo_mensual: 1400000,
  dias_laborables: 30,
  costo_servicios: 500000,
  costo_indirecto: 2000,
  factor_rendimiento: 1.0,
  margen_utilidad: 30
};

export const INITIAL_INSUMOS: Insumo[] = [
  {
    "id": 15,
    "nombre": "Harina",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 4600.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 16,
    "nombre": "Azucar Blanca",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 5600.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 17,
    "nombre": "Chips Cordillera 47%",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 71900.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 18,
    "nombre": "Sal",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 2510.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 19,
    "nombre": "Polvo para Hornear",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 9500.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 20,
    "nombre": "Huevos",
    "contenido_neto": 30.0,
    "unidad": "unidad",
    "precio": 17000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 21,
    "nombre": "Vainilla",
    "contenido_neto": 500.0,
    "unidad": "Ml",
    "precio": 9500.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 22,
    "nombre": "Cocoa",
    "contenido_neto": 1500.0,
    "unidad": "Gr",
    "precio": 70500.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 23,
    "nombre": "Aceite Girasol",
    "contenido_neto": 900.0,
    "unidad": "Gr",
    "precio": 8400.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 24,
    "nombre": "Bicarbonato",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 12400.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 25,
    "nombre": "Margarina Astra",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 14000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 26,
    "nombre": "Margarina H",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 14600.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 27,
    "nombre": "Canela en Polvo",
    "contenido_neto": 453.0,
    "unidad": "Gr",
    "precio": 55000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 28,
    "nombre": "Crema de Leche",
    "contenido_neto": 1100.0,
    "unidad": "Ml",
    "precio": 20269.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 29,
    "nombre": "Leche Condensada",
    "contenido_neto": 420.0,
    "unidad": "Gr",
    "precio": 12650.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 30,
    "nombre": "Chantilly",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 64800.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 31,
    "nombre": "Cobertura Negra",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 48000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 32,
    "nombre": "Chunks",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 69000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 33,
    "nombre": "Chips Blancas",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 47600.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 34,
    "nombre": "Arequipe",
    "contenido_neto": 500.0,
    "unidad": "Gr",
    "precio": 14700.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 35,
    "nombre": "Mani 3mm",
    "contenido_neto": 800.0,
    "unidad": "Gr",
    "precio": 33000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 36,
    "nombre": "Azucar Morena",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 5400.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 37,
    "nombre": "Azucar Pulverizada",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 9200.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 38,
    "nombre": "Caja 1/2",
    "contenido_neto": 1.0,
    "unidad": "unidad",
    "precio": 3500.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 39,
    "nombre": "Caja 1",
    "contenido_neto": 1.0,
    "unidad": "unidad",
    "precio": 4000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 40,
    "nombre": "Blonda 1/2",
    "contenido_neto": 1.0,
    "unidad": "unidad",
    "precio": 400.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 41,
    "nombre": "Blonda 1",
    "contenido_neto": 1.0,
    "unidad": "unidad",
    "precio": 500.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 42,
    "nombre": "Papel Encerado",
    "contenido_neto": 30.0,
    "unidad": "unidad",
    "precio": 7000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 43,
    "nombre": "Leche Entera",
    "contenido_neto": 1000.0,
    "unidad": "Ml",
    "precio": 3700.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 44,
    "nombre": "Coco Tostado",
    "contenido_neto": 250.0,
    "unidad": "Gr",
    "precio": 9330.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 45,
    "nombre": "Queso Crema",
    "contenido_neto": 800.0,
    "unidad": "Gr",
    "precio": 10000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 46,
    "nombre": "Chocubierta BL",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 51000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 47,
    "nombre": "Zanahoria",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 5000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 90.0
  },
  {
    "id": 48,
    "nombre": "Lim\u00f3n",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 4800.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 50.0
  },
  {
    "id": 49,
    "nombre": "Colorante Rojo en Polvo",
    "contenido_neto": 60.0,
    "unidad": "Gr",
    "precio": 8800.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 50,
    "nombre": "Fecula de Maiz",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 6600.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 51,
    "nombre": "Fresa",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 20000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 80.0
  },
  {
    "id": 52,
    "nombre": "Durazno",
    "contenido_neto": 425.0,
    "unidad": "Gr",
    "precio": 8200.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 53,
    "nombre": "Almendra Fileteada",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 60000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 54,
    "nombre": "Banano",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 2624.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 80.0
  },
  {
    "id": 55,
    "nombre": "Crema de Avellanas",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 59250.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 56,
    "nombre": "Mantequilla",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 27400.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 57,
    "nombre": "Harina de Avena",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 10000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 58,
    "nombre": "Cobertura 65%",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 74000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 59,
    "nombre": "Cobertura 30%",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 90250.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 61,
    "nombre": "Avena",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 8000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 62,
    "nombre": "Almendras",
    "contenido_neto": 150.0,
    "unidad": "Gr",
    "precio": 9500.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 63,
    "nombre": "Mora",
    "contenido_neto": 500.0,
    "unidad": "Gr",
    "precio": 4900.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  },
  {
    "id": 64,
    "nombre": "Sultana Triturada",
    "contenido_neto": 1000.0,
    "unidad": "Gr",
    "precio": 38000.0,
    "fecha_actualizacion": "2025-03-17",
    "rendimiento": 100.0
  }
];

export const INITIAL_RECETAS: Receta[] = [
  {
    id: 1,
    nombre: 'Galletas con Chips de Chocolate',
    porciones: 12,
    categoria: 'Galletas',
    tiempo_preparacion: 25,
    tiempo_coccion: 15,
    dificultad: 'Fácil',
    margen_sugerido: 40,
    ingredientes: [
      { id: 'ing-1', insumo_id: 15, cantidad: 250 },
      { id: 'ing-2', insumo_id: 16, cantidad: 120 },
      { id: 'ing-3', insumo_id: 17, cantidad: 150 },
      { id: 'ing-4', insumo_id: 20, cantidad: 2 },
      { id: 'ing-5', insumo_id: 21, cantidad: 10 },
      { id: 'ing-6', insumo_id: 19, cantidad: 5 },
      { id: 'ing-7', insumo_id: 18, cantidad: 3 }
    ]
  },
  {
    id: 2,
    nombre: 'Brownie Especial de Cocoa',
    porciones: 8,
    categoria: 'Brownie',
    tiempo_preparacion: 20,
    tiempo_coccion: 30,
    dificultad: 'Intermedio',
    margen_sugerido: 35,
    ingredientes: [
      { id: 'ing-8', insumo_id: 15, cantidad: 120 },
      { id: 'ing-9', insumo_id: 16, cantidad: 200 },
      { id: 'ing-10', insumo_id: 22, cantidad: 80 },
      { id: 'ing-11', insumo_id: 23, cantidad: 90 },
      { id: 'ing-12', insumo_id: 20, cantidad: 3 },
      { id: 'ing-13', insumo_id: 21, cantidad: 5 }
    ]
  }
];
