"""Crosswalk from an NSW SVTM vegetation formation name to an AS 3959 class.

Behaviour is identical to the original ``to_as3959_class``: case-insensitive keyword
matching, evaluated in a fixed order (rainforest before generic forest, etc.).
"""

from __future__ import annotations

from ..enums import As3959VegetationClass
from ..rules import CROSSWALK_EXCLUDE_KEYWORDS, CROSSWALK_RULES


def classify_formation(formation: str | None) -> As3959VegetationClass:
    """Map a formation string to an :class:`As3959VegetationClass`.

    Empty/None -> EXCLUDED. Unrecognised but non-empty -> UNKNOWN. These two sentinels
    are never recorded as findings (see ``CLASSIFIABLE_VEGETATION``).
    """
    if not formation:
        return As3959VegetationClass.EXCLUDED
    f = formation.lower()
    if any(keyword in f for keyword in CROSSWALK_EXCLUDE_KEYWORDS):
        return As3959VegetationClass.EXCLUDED
    for keywords, veg_class in CROSSWALK_RULES:
        if any(keyword in f for keyword in keywords):
            return As3959VegetationClass(veg_class)
    return As3959VegetationClass.UNKNOWN
