"""Crosswalk tests — the formation->class assertions from the original selftest."""

from __future__ import annotations

from bal_screening.domain.crosswalk import classify_formation
from bal_screening.enums import As3959VegetationClass as Veg


def test_sclerophyll_is_forest() -> None:
    assert classify_formation("Dry sclerophyll forests (Shrubby subformation)") is Veg.FOREST


def test_grasslands_is_grassland() -> None:
    assert classify_formation("Grasslands") is Veg.GRASSLAND


def test_rainforests_is_rainforest() -> None:
    assert classify_formation("Rainforests") is Veg.RAINFOREST


def test_not_classified_is_excluded() -> None:
    assert classify_formation("Not classified") is Veg.EXCLUDED


def test_none_is_excluded() -> None:
    assert classify_formation(None) is Veg.EXCLUDED


def test_rainforest_precedence_over_forest() -> None:
    # "rainforest" must be tested before the generic "forest" keyword.
    assert classify_formation("Subtropical Rainforest") is Veg.RAINFOREST


def test_unrecognised_is_unknown() -> None:
    assert classify_formation("Some Exotic Cropland") is Veg.UNKNOWN
