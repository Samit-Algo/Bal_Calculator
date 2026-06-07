"""BAL lookup tests — the bal_for assertions from the original selftest."""

from __future__ import annotations

from bal_screening.domain.bal_rules import lookup_bal
from bal_screening.enums import As3959VegetationClass as Veg
from bal_screening.enums import BalRating
from bal_screening.rules import BAL_ORDER

FOREST = Veg.FOREST
GRASS = Veg.GRASSLAND


def test_forest_within_100m_is_never_low() -> None:
    assert lookup_bal(FOREST, 7, 0) is BalRating.FZ
    assert lookup_bal(FOREST, 75, 0) is BalRating.BAL_12_5
    assert lookup_bal(FOREST, 100, 0) is BalRating.BAL_12_5


def test_grassland_fades_to_low_past_50m() -> None:
    assert lookup_bal(GRASS, 30, 0) is BalRating.BAL_12_5
    assert lookup_bal(GRASS, 80, 0) is BalRating.LOW


def test_small_slope_does_not_bite() -> None:
    assert lookup_bal(FOREST, 30, 1) is lookup_bal(FOREST, 30, 0)


def test_steep_slope_worsens_rating() -> None:
    steep = lookup_bal(FOREST, 30, 12).value
    flat = lookup_bal(FOREST, 30, 0).value
    assert BAL_ORDER.index(steep) > BAL_ORDER.index(flat)
