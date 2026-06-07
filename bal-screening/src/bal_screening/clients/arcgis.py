"""Shared ArcGIS ``identify`` helper, used by both the SVTM and BFPL clients."""

from __future__ import annotations

import logging
from typing import Any

import requests

from ..config import settings
from ..constants import (
    ARCGIS_IDENTIFY_HALF_EXTENT_DEG,
    ARCGIS_IMAGE_DISPLAY,
    ARCGIS_SR,
    ARCGIS_TOLERANCE,
)
from ..exceptions import ExternalServiceError
from ..models import Coordinate
from . import SESSION

logger = logging.getLogger(__name__)


def identify(mapserver: str, coord: Coordinate) -> list[dict[str, Any]]:
    """Run an ArcGIS ``identify`` at a point and return the ``results`` list.

    Request parameters are byte-for-byte identical to the original ``arcgis_identify``.
    """
    half = ARCGIS_IDENTIFY_HALF_EXTENT_DEG
    lat, lon = coord.lat, coord.lon
    params: dict[str, str | int] = {
        "geometry": f"{lon},{lat}",
        "geometryType": "esriGeometryPoint",
        "sr": ARCGIS_SR,
        "layers": "all",
        "tolerance": ARCGIS_TOLERANCE,
        "mapExtent": f"{lon-half},{lat-half},{lon+half},{lat+half}",
        "imageDisplay": ARCGIS_IMAGE_DISPLAY,
        "returnGeometry": "false",
        "f": "json",
    }
    try:
        r = SESSION.get(mapserver + "/identify", params=params, timeout=settings.http_timeout_s)
        r.raise_for_status()
        results = r.json().get("results", [])
    except requests.RequestException as exc:
        raise ExternalServiceError(f"ArcGIS identify failed for {mapserver}: {exc}") from exc
    logger.debug("ArcGIS identify %s -> %d result(s)", mapserver, len(results))
    return results
