"""Elevation client: samples SRTM elevations and derives per-bearing slope."""

from __future__ import annotations

import logging
import math
from typing import Any

import requests

from ..config import settings
from ..constants import BEARINGS, ELEVATION
from ..exceptions import ExternalServiceError
from ..geometry import offset
from ..models import Coordinate
from . import SESSION

logger = logging.getLogger(__name__)


class ElevationClient:
    """Computes downslope-outward gradient (degrees) along each compass bearing."""

    def __init__(self, endpoint: str = ELEVATION) -> None:
        self._endpoint = endpoint

    def slopes_by_bearing(self, coord: Coordinate) -> dict[str, float]:
        """Return ``{bearing: slope_deg}`` (positive = downslope outward from centre).

        One batched elevation request for the centre plus the eight ring points, then
        ``round(degrees(atan2(centre - h, ring_m)), 1)`` per bearing — unchanged.
        """
        ring_m = settings.ring_distance_m
        lat, lon = coord.lat, coord.lon
        pts = [(lat, lon)] + [offset(lat, lon, b, ring_m) for b in BEARINGS.values()]
        locs = "|".join(f"{a},{o}" for a, o in pts)
        try:
            r = SESSION.get(
                self._endpoint, params={"locations": locs}, timeout=settings.http_timeout_s
            )
            r.raise_for_status()
            payload: dict[str, Any] = r.json()
            elev = [x["elevation"] for x in payload["results"]]
        except (requests.RequestException, KeyError, ValueError) as exc:
            raise ExternalServiceError(f"Elevation lookup failed: {exc}") from exc
        centre = elev[0]
        slopes = {
            name: round(math.degrees(math.atan2(centre - h, ring_m)), 1)
            for name, h in zip(BEARINGS, elev[1:], strict=False)
        }
        logger.debug("slopes by bearing: %s", slopes)
        return slopes
