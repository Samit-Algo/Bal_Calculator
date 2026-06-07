"""Assessment orchestration: geocode -> vegetation/slope/BFPL -> indicative BAL."""

from __future__ import annotations

import logging
import time

from .clients.bushfire_prone import BfplClient
from .clients.elevation import ElevationClient
from .clients.geocoding import Geocoder
from .clients.vegetation import SvtmVegetationClient
from .config import settings
from .constants import BEARINGS, STEPS_M
from .domain.bal_rules import lookup_bal
from .domain.crosswalk import classify_formation
from .enums import CLASSIFIABLE_VEGETATION, BalRating
from .geometry import offset
from .models import (
    AssessmentResult,
    Coordinate,
    GoverningCase,
    VegetationFinding,
)
from .rules import BAL_ORDER

logger = logging.getLogger(__name__)


class BalAssessmentService:
    """Runs a full BAL screening for an address.

    Clients are injectable for testing; by default the real HTTP clients are used.
    """

    def __init__(
        self,
        geocoder: Geocoder | None = None,
        vegetation: SvtmVegetationClient | None = None,
        bfpl: BfplClient | None = None,
        elevation: ElevationClient | None = None,
    ) -> None:
        self._geocoder = geocoder or Geocoder()
        self._vegetation = vegetation or SvtmVegetationClient()
        self._bfpl = bfpl or BfplClient()
        self._elevation = elevation or ElevationClient()

    def assess(self, address: str, debug: bool = False) -> AssessmentResult:
        """Assess ``address`` and return a fully populated :class:`AssessmentResult`."""
        coord = self._geocoder.geocode(address)
        logger.debug("centre point: %s,%s", coord.lat, coord.lon)

        # Preserved from the original: an unconditional SVTM lookup at the centre point.
        # Its result is discarded (it only ever fed the debug dump), but the call is kept
        # so network behaviour is identical.
        self._vegetation.formation_at(coord)

        bfpl_results = self._bfpl.query(coord)
        prone = len(bfpl_results) > 0
        slopes = self._elevation.slopes_by_bearing(coord)
        findings = self._scan(coord, slopes)

        # Keep the FIRST worst case; governing is None when the result is BAL-LOW.
        final: BalRating = BalRating.LOW
        governing: VegetationFinding | None = None
        best = -1
        for rec in findings:
            idx = BAL_ORDER.index(rec.bal.value)
            if idx > best:
                best, final, governing = idx, rec.bal, rec
        if final == BalRating.LOW:
            governing = None

        if debug and governing is not None:
            logger.debug(
                "raw SVTM at governing point (%s, %s m)",
                governing.bearing,
                governing.distance_m,
            )
            self._vegetation.formation_at(Coordinate(governing.lat, governing.lon))

        return AssessmentResult(
            address=address,
            coordinate=coord,
            bushfire_prone_land=prone,
            bfpl_attributes=(bfpl_results[0]["attributes"] if prone else None),
            slope_by_bearing_deg=slopes,
            classified_veg_found=findings,
            governing_case=(
                GoverningCase.from_finding(governing) if governing else None
            ),
            estimated_bal=final,
        )

    def _scan(
        self, coord: Coordinate, slopes: dict[str, float]
    ) -> list[VegetationFinding]:
        """Walk each bearing outward, recording every classified-vegetation hit.

        Mirrors the original ``scan``: same bearings, same step distances, the same
        polite inter-request delay, and the same per-hit BAL lookup.
        """
        records: list[VegetationFinding] = []
        for name, bdeg in BEARINGS.items():
            for d in STEPS_M:
                plat, plon = offset(coord.lat, coord.lon, bdeg, d)
                found = self._vegetation.formation_at(Coordinate(plat, plon))
                time.sleep(settings.request_delay_s)
                formation = found.formation if found else None
                pct_id = found.pct_id if found else None
                pct_name = found.pct_name if found else None
                veg = classify_formation(formation)
                if veg in CLASSIFIABLE_VEGETATION:
                    slope = slopes.get(name, 0)
                    records.append(
                        VegetationFinding(
                            bearing=name,
                            distance_m=d,
                            lat=plat,
                            lon=plon,
                            pct_id=pct_id,
                            pct_name=pct_name,
                            nsw_formation=formation,  # type: ignore[arg-type]  # non-None here
                            as3959_class=veg,
                            slope_deg=slope,
                            bal=lookup_bal(veg, d, slope),
                        )
                    )
        return records
