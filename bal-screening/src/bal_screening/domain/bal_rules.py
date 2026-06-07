"""Indicative AS 3959 Method-1 BAL lookup (``bal_for`` from the original prototype)."""

from __future__ import annotations

from ..enums import As3959VegetationClass, BalRating
from ..rules import BAL_ORDER, BAL_TABLE_FLAT, SLOPE_BAND_ONE_DEG, SLOPE_BAND_TWO_DEG


def lookup_bal(
    veg: As3959VegetationClass, distance_m: float, slope_deg: float
) -> BalRating:
    """Indicative Method-1 lookup.

    Downslope shifts the result worse (crude approximation: >=5 deg = one band worse,
    >=10 deg = two bands worse). Logic and thresholds are unchanged from the original.
    """
    table = BAL_TABLE_FLAT.get(veg.value)
    if table is None:
        return BalRating.LOW
    base = "BAL-LOW"
    for max_d, bal in table:
        if distance_m <= max_d:
            base = bal
            break
    if base != "BAL-LOW":
        steps = (
            2 if slope_deg >= SLOPE_BAND_TWO_DEG
            else (1 if slope_deg >= SLOPE_BAND_ONE_DEG else 0)
        )
        base = BAL_ORDER[min(BAL_ORDER.index(base) + steps, len(BAL_ORDER) - 1)]
    return BalRating(base)
