"""Bushfire-Prone Land (BFPL) client: NSW BFPL polygon ``identify`` lookup."""

from __future__ import annotations

from typing import Any

from ..constants import BFPL_MAPSERVER
from ..models import Coordinate
from .arcgis import identify


class BfplClient:
    """Queries whether a coordinate falls on mapped Bushfire-Prone Land."""

    def __init__(self, mapserver: str = BFPL_MAPSERVER) -> None:
        self._mapserver = mapserver

    def query(self, coord: Coordinate) -> list[dict[str, Any]]:
        """Return the raw BFPL identify results (empty list when not bushfire-prone)."""
        return identify(self._mapserver, coord)
