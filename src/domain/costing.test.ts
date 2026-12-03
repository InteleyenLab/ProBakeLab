import { describe, expect, it } from "vitest";
import { costRecipe, productionNote } from "./costing";

describe("advanced pastry costing", () => {
  it("includes waste in the cost per portion", () => {
    const result = costRecipe([{ name: "Chocolate", grams: 500, pricePerGram: 0.08 }], 10);
    expect(result.costPerPortion).toBeCloseTo(4.32);
  });
  it("flags humidity risk for fermentation", () => {
    expect(productionNote(26, 80).fermentationRisk).toBe("high");
  });
});