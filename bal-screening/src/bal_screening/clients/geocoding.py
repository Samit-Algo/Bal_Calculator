"""Address geocoding.

Behaviour preserved from the original prototype: try the official NSW G-NAF address
point first (matches Trees Near Me), then fall back to OpenStreetMap Nominatim.

Composition:
  * :class:`NswAddressPointGeocoder` — primary, official NSW points (with retries).
  * :class:`NominatimGeocoder`        — keyless OSM fallback.
  * :class:`Geocoder`                 — orchestrates "NSW first, then Nominatim".
"""

from __future__ import annotations

import logging

import requests

from ..config import settings
from ..constants import NOMINATIM, NSW_ADDRESSPOINT
from ..exceptions import GeocodingError
from ..models import Coordinate
from . import SESSION

logger = logging.getLogger(__name__)

# Words stripped when building the NSW AddressPoint WHERE clause (street types + locale).
_STREET_TYPES: frozenset[str] = frozenset(
    {
        "RD", "ROAD", "ST", "STREET", "AVE", "AV", "AVENUE", "DR", "DRIVE", "LN", "LANE",
        "CT", "COURT", "PL", "PLACE", "CR", "CRES", "CRESCENT", "CCT", "CIRCUIT", "HWY",
        "HIGHWAY", "PDE", "PARADE", "TCE", "TERRACE", "CL", "CLOSE", "WAY", "BVD", "BLVD",
        "BOULEVARD", "GR", "GROVE", "SQ", "SQUARE", "POINT", "PT",
    }
)
_STOP_WORDS: frozenset[str] = frozenset({"NSW", "AUSTRALIA", "AU"})

# Number of NSW geocode attempts; timeout grows 20, 30, 40 s across tries (preserved).
_NSW_TRIES = 3
_NSW_BASE_TIMEOUT_S = 20
_NSW_TIMEOUT_STEP_S = 10


def _build_nsw_where(address: str) -> str | None:
    """Build an ArcGIS WHERE clause from a free-text address.

    Drops street-type words (Rd/Road, St/Street, ...) so abbreviations still match, and
    matches the distinctive street + suburb tokens regardless of order. Returns None when
    no usable keyword survives. Logic unchanged from the original ``_nsw_where``.
    """
    toks = [t for t in address.upper().replace(",", " ").split() if t]
    house: str | None = None
    keys: list[str] = []
    for t in toks:
        if t in _STOP_WORDS:
            continue
        if t.isdigit() and len(t) == 4:  # postcode
            continue
        if house is None and any(c.isdigit() for c in t):  # first house-number token (22, 22A)
            house = t.replace("'", "''")
            continue
        if t in _STREET_TYPES:
            continue
        keys.append(t.replace("'", "''"))
    if not keys:
        return None
    parts = [f"UPPER(address) LIKE '{house} %'"] if house else []
    parts += [f"UPPER(address) LIKE '%{k}%'" for k in keys]
    return " AND ".join(parts)


class NswAddressPointGeocoder:
    """Official NSW G-NAF address-point geocoder (DCS Spatial Services)."""

    def geocode(self, address: str) -> Coordinate | None:
        """Return the official NSW point, or None if unmatched/unreachable.

        Retries up to ``_NSW_TRIES`` times with growing timeouts; on persistent network
        failure returns None so the caller can fall back (preserved behaviour).
        """
        where = _build_nsw_where(address)
        if not where:
            return None
        params: dict[str, str | int] = {
            "where": where,
            "outFields": "address",
            "returnGeometry": "true",
            "outSR": "4326",
            "f": "json",
            "resultRecordCount": 1,
            "orderByFields": "addresspointtype",
        }
        for i in range(_NSW_TRIES):
            try:
                r = SESSION.get(
                    NSW_ADDRESSPOINT,
                    params=params,
                    timeout=_NSW_BASE_TIMEOUT_S + _NSW_TIMEOUT_STEP_S * i,
                )
                r.raise_for_status()
                feats = r.json().get("features", [])
                if not feats:
                    return None
                g = feats[0]["geometry"]
                return Coordinate(float(g["y"]), float(g["x"]))
            except requests.RequestException:
                if i == _NSW_TRIES - 1:
                    return None  # unreachable -> let caller fall back
        return None


class NominatimGeocoder:
    """Keyless OpenStreetMap Nominatim geocoder (fallback)."""

    def geocode(self, address: str) -> Coordinate | None:
        """Return the first Nominatim hit, or None if there are no matches."""
        params: dict[str, str | int] = {"q": address, "format": "json", "limit": 1}
        r = SESSION.get(NOMINATIM, params=params, timeout=settings.http_timeout_s)
        r.raise_for_status()
        hits = r.json()
        if not hits:
            return None
        return Coordinate(float(hits[0]["lat"]), float(hits[0]["lon"]))


class Geocoder:
    """Composite geocoder: official NSW point first, OSM Nominatim fallback."""

    def __init__(
        self,
        nsw: NswAddressPointGeocoder | None = None,
        nominatim: NominatimGeocoder | None = None,
    ) -> None:
        self._nsw = nsw or NswAddressPointGeocoder()
        self._nominatim = nominatim or NominatimGeocoder()

    def geocode(self, address: str) -> Coordinate:
        """Resolve ``address`` to a :class:`Coordinate` or raise :class:`GeocodingError`."""
        pt = self._nsw.geocode(address)
        if pt:
            logger.debug("geocoded via NSW AddressPoint: %s", pt)
            return pt
        pt = self._nominatim.geocode(address)
        if pt:
            logger.debug("geocoded via Nominatim fallback: %s", pt)
            return pt
        raise GeocodingError(f"Could not geocode: {address}")
