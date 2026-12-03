export type Ingredient = { name: string; grams: number; pricePerGram: number };

export function costRecipe(ingredients: Ingredient[], portions: number, wasteRate = 0.08) {
  if (portions <= 0) throw new Error("portions must be positive");
  const rawCost = ingredients.reduce((sum, item) => sum + item.grams * item.pricePerGram, 0);
  const adjustedCost = rawCost * (1 + wasteRate);
  return { rawCost, adjustedCost, costPerPortion: adjustedCost / portions };
}

export function productionNote(temperatureC: number, humidity: number) {
  const risk = humidity > 75 ? "high" : humidity > 60 ? "medium" : "low";
  return { temperatureC, humidity, fermentationRisk: risk };
}