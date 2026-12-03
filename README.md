# ProBakeLab

Laboratorio avanzado para costeo y control de variables en repostería profesional.

## Público objetivo

Reposteros avanzados, pastelerías de producción y equipos que necesitan medir costos por porción y documentar condiciones de proceso.

## Qué incluye

- Costeo por ingredientes y gramos.
- Ajuste por desperdicio.
- Costo por porción.
- Registro de temperatura y humedad.
- Señal de riesgo de fermentación para apoyar la planificación.

## Arquitectura

- `src/domain/costing.ts`: funciones de costeo y condiciones de producción.
- `src/domain/costing.test.ts`: pruebas automatizadas.
- `src/`: núcleo TypeScript independiente de la interfaz.

## Uso local

```bash
npm install
npm run dev
npm run build
```

## Estado

Laboratorio técnico para repostería avanzada. Las señales de proceso son orientativas y deben validarse con la receta, el equipo y las condiciones reales de cada obrador.