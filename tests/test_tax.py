"""設計書 DES-001 の 6章のテストケース（TC-1〜15）。

ケースの選び方（同値分割・境界値・誤った実装との区別）は設計書 5章を参照。
"""

import pytest

from app.tax import TaxCategory, price_with_tax, total_with_tax

S = TaxCategory.STANDARD
R = TaxCategory.REDUCED


@pytest.mark.parametrize(
    "case_id, amount, category, expected",
    [
        ("TC-1", 1000, S, 1100),
        ("TC-2", 1000, R, 1080),
        ("TC-3", 99, S, 108),  # 四捨五入なら 109
        ("TC-4", 0, S, 0),
        ("TC-10", 1, S, 1),  # 税 0.1 円を切り捨て
        ("TC-11", 99, R, 106),  # 軽減の端数 0.92。四捨五入なら 107
        ("TC-12", 10**18 + 1, S, 1_100_000_000_000_000_001),  # 小数で計算すると誤差が出る
    ],
)
def test_price_with_tax(case_id, amount, category, expected):
    assert price_with_tax(amount, category) == expected


def test_tc5_total_rounds_per_item():
    # 合計してから切り捨てると 215
    assert total_with_tax([(99, S), (99, R)]) == 214


def test_tc6_total_empty():
    assert total_with_tax([]) == 0


def test_tc7_negative_amount():
    with pytest.raises(ValueError):
        price_with_tax(-1, S)


@pytest.mark.parametrize(
    "case_id, amount",
    [
        ("TC-8", 100.5),
        ("TC-8", True),
        ("TC-13", None),
        ("TC-13", "100"),
    ],
)
def test_non_integer_amount(case_id, amount):
    with pytest.raises(TypeError):
        price_with_tax(amount, S)


@pytest.mark.parametrize(
    "case_id, category",
    [
        ("TC-9", "standard"),
        ("TC-14", None),
        ("TC-14", 10),
    ],
)
def test_invalid_category(case_id, category):
    with pytest.raises(ValueError):
        price_with_tax(100, category)


def test_tc15_total_with_invalid_item():
    with pytest.raises(ValueError):
        total_with_tax([(100, S), (-1, S)])
