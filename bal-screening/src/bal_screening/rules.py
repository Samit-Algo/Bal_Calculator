"""AS 3959 lookup data: BAL ordering, indicative distance table, and the crosswalk map.

These values are the heart of the screening logic and are reproduced VERBATIM from the
original prototype. The BAL_TABLE_FLAT comment (including the "REPLACE WITH THE EXACT
AS 3959 TABLES" note) is intentionally preserved.
"""

from __future__ import annotations

# Severity order, lowest to highest. Index into this list to compare / shift ratings.
BAL_ORDER: list[str] = ["BAL-LOW", "BAL-12.5", "BAL-19", "BAL-29", "BAL-40", "BAL-FZ"]

# ----------------------------------------------------------------------
# INDICATIVE AS 3959 Method-1 thresholds, FDI=100, flat/upslope.
# Per veg: ordered (max_distance_m, BAL); first row whose max >= d wins.
# Woody classes carry BAL-12.5 out to the full 100 m assessment limit
# (forest within 100 m is never BAL-LOW under AS 3959).
# >>> REPLACE WITH THE EXACT AS 3959 TABLES <<<
# ----------------------------------------------------------------------
BAL_TABLE_FLAT: dict[str, list[tuple[int, str]]] = {
    "forest":     [(10, "BAL-FZ"), (17, "BAL-40"), (25, "BAL-29"), (40, "BAL-19"), (100, "BAL-12.5")],
    "rainforest": [(7,  "BAL-FZ"), (12, "BAL-40"), (18, "BAL-29"), (30, "BAL-19"), (100, "BAL-12.5")],
    "woodland":   [(8,  "BAL-FZ"), (14, "BAL-40"), (20, "BAL-29"), (33, "BAL-19"), (100, "BAL-12.5")],
    "shrubland":  [(8,  "BAL-FZ"), (14, "BAL-40"), (20, "BAL-29"), (33, "BAL-19"), (100, "BAL-12.5")],
    "grassland":  [(5,  "BAL-FZ"), (9,  "BAL-40"), (13, "BAL-29"), (20, "BAL-19"), (50,  "BAL-12.5")],
}

# Downslope severity shift (crude approximation): one band worse at >=5 deg, two at >=10.
SLOPE_BAND_ONE_DEG = 5
SLOPE_BAND_TWO_DEG = 10

# ----------------------------------------------------------------------
# Crosswalk: NSW SVTM vegetation formation -> AS 3959 class (ordered keyword match).
# Each entry: (keywords that select the class, class string). Evaluated top to bottom;
# the FIRST entry with any matching keyword wins. Order is significant and preserved
# from the original (e.g. "rainforest" must be tested before generic "forest").
# ----------------------------------------------------------------------
CROSSWALK_EXCLUDE_KEYWORDS: tuple[str, ...] = ("not classified", "not native")
CROSSWALK_RULES: list[tuple[tuple[str, ...], str]] = [
    (("rainforest",), "rainforest"),
    (("forest", "sclerophyll"), "forest"),
    (("woodland",), "woodland"),
    (("heath", "shrubland", "alpine"), "shrubland"),
    (("grass", "wetland"), "grassland"),
]
