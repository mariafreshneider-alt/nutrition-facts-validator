#!/usr/bin/env python3
"""
Перевірка довідкової таблиці харчової цінності (74 продукти).

Дві незалежні перевірки якості даних:
1. Межі значень — калорії/білки/жири/вуглеводи у фізично можливому діапазоні,
   а сума Б+Ж+В не перевищує 100 г на 100 г продукту.
2. Узгодженість за формулою Атуотера — калорійність, порахована з Б/Ж/В
   (4 ккал/г білка, 9 ккал/г жиру, 4 ккал/г вуглеводів), має збігатися
   із заявленими калоріями в межах допуску (15% або 25 ккал, що більше).
   Продукти з високим вмістом клітковини (какао, перець) виключені:
   для них формула Атуотера систематично завищує розбіжність.

Джерело даних: data/nutrition_data.py — таблиця, складена для проєкту
"Пампух" (застосунок-помічник на кухні) на основі типових довідкових
джерел (на кшталт USDA FoodData Central), без звірки з першоджерелом
і без перевірки дієтологом. Це перевірка внутрішньої узгодженості
таблиці, а не підтвердження точності самих значень.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "data"))
from nutrition_data import PER100

ATWATER_TOLERANCE_PCT = 0.15
ATWATER_TOLERANCE_MIN_KCAL = 25
FIBER_HEAVY_EXCEPTIONS = {"cocoa", "pepper"}


def check_bounds(product_id, kcal, protein, fat, carbs):
    issues = []
    if not (0 <= kcal <= 900):
        issues.append(f"калорії поза межами (0-900): {kcal}")
    if not (0 <= protein <= 100):
        issues.append(f"білки поза межами (0-100): {protein}")
    if not (0 <= fat <= 100):
        issues.append(f"жири поза межами (0-100): {fat}")
    if not (0 <= carbs <= 100):
        issues.append(f"вуглеводи поза межами (0-100): {carbs}")
    if protein + fat + carbs > 100.5:
        issues.append(f"сума Б+Ж+В > 100 г: {protein + fat + carbs:.1f}")
    return issues


def check_atwater(product_id, kcal, protein, fat, carbs):
    if product_id in FIBER_HEAVY_EXCEPTIONS or kcal <= 20:
        return []
    computed = 4 * protein + 9 * fat + 4 * carbs
    tolerance = max(ATWATER_TOLERANCE_MIN_KCAL, ATWATER_TOLERANCE_PCT * kcal)
    diff = abs(computed - kcal)
    if diff > tolerance:
        return [
            f"розбіжність з формулою Атуотера: заявлено {kcal} ккал, "
            f"розраховано {computed:.0f} ккал (різниця {diff:.0f}, допуск {tolerance:.0f})"
        ]
    return []


def main():
    all_issues = {}
    for product_id, (kcal, protein, fat, carbs, note) in PER100.items():
        issues = check_bounds(product_id, kcal, protein, fat, carbs)
        issues += check_atwater(product_id, kcal, protein, fat, carbs)
        if issues:
            all_issues[product_id] = issues

    print(f"Перевірено продуктів: {len(PER100)}")
    print(f"Продуктів без зауважень: {len(PER100) - len(all_issues)}")

    if all_issues:
        print(f"\nЗнайдено зауваження для {len(all_issues)} продукт(ів):")
        for product_id, issues in all_issues.items():
            print(f"\n  {product_id}:")
            for issue in issues:
                print(f"    - {issue}")
        sys.exit(1)

    print("\nOK: усі 74 продукти пройшли перевірку меж значень і узгодженості з формулою Атуотера.")
    sys.exit(0)


if __name__ == "__main__":
    main()
