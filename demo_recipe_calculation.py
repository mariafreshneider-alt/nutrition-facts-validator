#!/usr/bin/env python3
"""
Демонстрація: як рахується харчова цінність рецепта з довідкової таблиці.

Це ІЛЮСТРАТИВНИЙ приклад (не реальний рецепт із застосунку "Пампух"),
створений, щоб показати методологію розрахунку: переведення кількості
кожного інгредієнта (грами, штуки, ложки...) у грами, множення на
значення з таблиці PER100 і підсумовування на порцію.

Та сама логіка (переведення одиниць у грами, розрахунок на порцію)
використовується в калькуляторі застосунку "Пампух" (Swift,
NutritionCalculator.swift) — тут вона відтворена в Python для демонстрації.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "data"))
from nutrition_data import PER100, DENSITY, PIECE, SLICE, CLOVE, TBSP, TSP, PINCH, DEFAULT_TBSP


def grams(product_id, amount, unit):
    """Переводить кількість інгредієнта в грами за типом одиниці виміру."""
    if unit == "gram":
        return amount
    if unit == "kilogram":
        return amount * 1000
    if unit == "milliliter":
        return amount * DENSITY.get(product_id, 1.0)
    if unit == "liter":
        return amount * 1000 * DENSITY.get(product_id, 1.0)
    if unit == "piece":
        return amount * PIECE[product_id] if product_id in PIECE else None
    if unit == "slice":
        return amount * SLICE[product_id] if product_id in SLICE else None
    if unit == "clove":
        return amount * CLOVE[product_id] if product_id in CLOVE else None
    if unit == "tablespoon":
        return amount * TBSP.get(product_id, DEFAULT_TBSP)
    if unit == "teaspoon":
        return amount * TSP.get(product_id, TBSP.get(product_id, DEFAULT_TBSP) / 3)
    if unit == "pinch":
        return amount * PINCH.get(product_id, 0.3)
    return None


# Приклад рецепта: "Омлет із сиром і помідором" (ілюстративний, 2 порції)
EXAMPLE_RECIPE = {
    "name": "Омлет із сиром і помідором (приклад)",
    "servings": 2,
    "ingredients": [
        ("egg", 3, "piece"),
        ("cheese", 50, "gram"),
        ("tomato", 1, "piece"),
        ("oil", 1, "tablespoon"),
        ("milk", 50, "milliliter"),
    ],
}


def calculate(recipe):
    totals = {"kcal": 0.0, "protein": 0.0, "fat": 0.0, "carbs": 0.0}
    lines = []
    for product_id, amount, unit in recipe["ingredients"]:
        g = grams(product_id, amount, unit)
        if g is None:
            lines.append(f"  {product_id}: не вдалося перевести {amount} {unit} у грами")
            continue
        kcal, protein, fat, carbs, note = PER100[product_id]
        factor = g / 100
        totals["kcal"] += kcal * factor
        totals["protein"] += protein * factor
        totals["fat"] += fat * factor
        totals["carbs"] += carbs * factor
        lines.append(
            f"  {product_id:12s} {amount:>5} {unit:10s} -> {g:6.1f} г  "
            f"({kcal * factor:5.0f} ккал, Б {protein * factor:4.1f}, Ж {fat * factor:4.1f}, В {carbs * factor:4.1f})"
        )
    return totals, lines


def main():
    recipe = EXAMPLE_RECIPE
    totals, lines = calculate(recipe)
    servings = recipe["servings"]

    print(f"Рецепт: {recipe['name']}")
    print(f"Порцій: {servings}\n")
    print("За інгредієнтами:")
    for line in lines:
        print(line)

    print(f"\nУсього на рецепт:")
    print(f"  {totals['kcal']:.0f} ккал, Б {totals['protein']:.1f} г, "
          f"Ж {totals['fat']:.1f} г, В {totals['carbs']:.1f} г")

    print(f"\nНа порцію (÷{servings}):")
    print(f"  {totals['kcal'] / servings:.0f} ккал, Б {totals['protein'] / servings:.1f} г, "
          f"Ж {totals['fat'] / servings:.1f} г, В {totals['carbs'] / servings:.1f} г")

    # Перевірка власного результату формулою Атуотера (та сама логіка,
    # що й у validate_nutrition_table.py, але застосована до підсумку рецепта)
    atwater = 4 * totals["protein"] + 9 * totals["fat"] + 4 * totals["carbs"]
    diff_pct = abs(atwater - totals["kcal"]) / totals["kcal"] * 100
    print(f"\nПеревірка формулою Атуотера: розраховано {atwater:.0f} ккал "
          f"проти підсумку {totals['kcal']:.0f} ккал (розбіжність {diff_pct:.1f}%)")


if __name__ == "__main__":
    main()
