"""税込金額の計算（設計書: docs/design-tax.md / DES-001）。"""

from enum import Enum


class TaxCategory(Enum):
    """税区分（FR-2）。"""

    STANDARD = "standard"  # 標準 10%
    REDUCED = "reduced"  # 軽減 8%


_RATE_PERCENT = {
    TaxCategory.STANDARD: 10,
    TaxCategory.REDUCED: 8,
}


def price_with_tax(amount: int, category: TaxCategory) -> int:
    """税抜金額から税込金額を返す。1円未満は切り捨て（FR-1, FR-3）。"""
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise TypeError("税抜金額は整数で指定してください")  # VR-2
    if amount < 0:
        raise ValueError("税抜金額に負の数は指定できません")  # VR-1
    if not isinstance(category, TaxCategory):
        raise ValueError(f"税区分が不正です: {category!r}")  # VR-3

    rate = _RATE_PERCENT[category]
    # 整数だけで計算し、大きな金額でも誤差を出さない（FR-5）
    return amount + amount * rate // 100


def total_with_tax(items: list[tuple[int, TaxCategory]]) -> int:
    """明細ごとに税込金額を出して合計する（FR-4）。"""
    return sum(price_with_tax(amount, category) for amount, category in items)
