"""Planar geometry helpers for projecting points along compass bearings."""

from __future__ import annotations

import math

from .constants import EARTH_RADIUS_M


def offset(lat: float, lon: float, bearing_deg: float, dist_m: float) -> tuple[float, float]:
    """Return the (lat, lon) ``dist_m`` metres from a point along ``bearing_deg``.

    Flat-earth approximation (adequate at the <=100 m scale used here), moved verbatim
    from the original prototype.
    """
    br = math.radians(bearing_deg)
    dlat = (dist_m * math.cos(br)) / EARTH_RADIUS_M
    dlon = (dist_m * math.sin(br)) / (EARTH_RADIUS_M * math.cos(math.radians(lat)))
    return lat + math.degrees(dlat), lon + math.degrees(dlon)
