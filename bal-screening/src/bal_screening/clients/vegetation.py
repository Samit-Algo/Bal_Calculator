"""SVTM vegetation client: the NSW State Vegetation Type Map ``identify`` lookup."""

from __future__ import annotations

import logging
from typing import NamedTuple

from ..constants import SVTM_MAPSERVER
from ..models import Coordinate
from .arcgis import identify

logger = logging.getLogger(__name__)


class SvtmFormation(NamedTuple):
    """A classified SVTM hit: the formation name plus its Plant Community Type id/name."""

    formation: str
    pct_id: int | None
    pct_name: str | None


class SvtmVegetationClient:
    """Looks up the vegetation formation at a coordinate from the NSW SVTM service."""

    def __init__(self, mapserver: str = SVTM_MAPSERVER) -> None:
        self._mapserver = mapserver

    def formation_at(self, coord: Coordinate) -> SvtmFormation | None:
        """Return the classified :class:`SvtmFormation` at a point, or None if unclassified.

        Parsing is identical to the original ``formation_at``: take the first result with
        a non-"Not classified" ``vegForm``/``vegClass``/``PCTName``, then carry the PCT id
        and name alongside it.
        """
        results = identify(self._mapserver, coord)
        logger.debug("raw SVTM at %s,%s: %s", coord.lat, coord.lon, results)
        for res in results:
            attrs = res.get("attributes", {}) or {}
            form = attrs.get("vegForm") or attrs.get("vegClass") or attrs.get("PCTName")
            if form and str(form).strip().lower() != "not classified":
                pct_id_raw = attrs.get("PCTID")
                try:
                    pct_id: int | None = int(pct_id_raw)  # type: ignore[arg-type]
                except (TypeError, ValueError):
                    pct_id = None
                pct_name = attrs.get("PCTName")
                if pct_name and str(pct_name).strip().lower() == "not classified":
                    pct_name = None
                return SvtmFormation(str(form), pct_id, pct_name)
        return None
