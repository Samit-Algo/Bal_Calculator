"""Typed enumerations for vegetation classes and BAL ratings.

The string ``value`` of each member MUST equal the literal strings produced by the
original prototype (e.g. ``"forest"``, ``"BAL-12.5"``) so the JSON output is unchanged.
"""

from __future__ import annotations

from enum import Enum


class As3959VegetationClass(str, Enum):
    """AS 3959 vegetation class, plus the prototype's two non-assessable sentinels."""

    FOREST = "forest"
    RAINFOREST = "rainforest"
    WOODLAND = "woodland"
    SHRUBLAND = "shrubland"
    GRASSLAND = "grassland"
    # Sentinels returned by the crosswalk but never recorded as a finding.
    EXCLUDED = "excluded"
    UNKNOWN = "unknown"


# The classes that count as classified vegetation worth recording (matches the original
# membership test in ``scan``: forest / woodland / shrubland / grassland / rainforest).
CLASSIFIABLE_VEGETATION: frozenset[As3959VegetationClass] = frozenset(
    {
        As3959VegetationClass.FOREST,
        As3959VegetationClass.WOODLAND,
        As3959VegetationClass.SHRUBLAND,
        As3959VegetationClass.GRASSLAND,
        As3959VegetationClass.RAINFOREST,
    }
)


class BalRating(str, Enum):
    """Bushfire Attack Level ratings, ordered from lowest to highest severity."""

    LOW = "BAL-LOW"
    BAL_12_5 = "BAL-12.5"
    BAL_19 = "BAL-19"
    BAL_29 = "BAL-29"
    BAL_40 = "BAL-40"
    FZ = "BAL-FZ"
