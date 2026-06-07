"""Dataclasses for structured data, each with a ``to_dict()`` that reproduces the
original prototype's JSON shape EXACTLY (key names and insertion order included).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .constants import FDI, SCREENING_DISCLAIMER
from .enums import As3959VegetationClass, BalRating


@dataclass(frozen=True)
class Coordinate:
    """A WGS-84 latitude/longitude pair."""

    lat: float
    lon: float

    def to_dict(self) -> dict[str, float]:
        return {"lat": self.lat, "lon": self.lon}


@dataclass(frozen=True)
class VegetationFinding:
    """One classified-vegetation hit found while scanning a bearing."""

    bearing: str
    distance_m: int
    lat: float
    lon: float
    pct_id: int | None
    pct_name: str | None
    nsw_formation: str
    as3959_class: As3959VegetationClass
    slope_deg: float
    bal: BalRating

    def to_dict(self) -> dict[str, Any]:
        # Key order matches the original record dict built in ``scan``.
        return {
            "bearing": self.bearing,
            "distance_m": self.distance_m,
            "lat": self.lat,
            "lon": self.lon,
            "pct_id": self.pct_id,
            "pct_name": self.pct_name,
            "nsw_formation": self.nsw_formation,
            "as3959_class": self.as3959_class.value,
            "slope_deg": self.slope_deg,
            "bal": self.bal.value,
        }


@dataclass(frozen=True)
class GoverningCase:
    """The single worst-case finding that drives the overall BAL rating."""

    bearing: str
    distance_m: int
    as3959_class: As3959VegetationClass
    slope_deg: float
    lat: float
    lon: float

    @classmethod
    def from_finding(cls, finding: VegetationFinding) -> GoverningCase:
        """Project a :class:`VegetationFinding` onto the governing-case subset of fields."""
        return cls(
            bearing=finding.bearing,
            distance_m=finding.distance_m,
            as3959_class=finding.as3959_class,
            slope_deg=finding.slope_deg,
            lat=finding.lat,
            lon=finding.lon,
        )

    def to_dict(self) -> dict[str, Any]:
        # Key order matches the original governing_case projection.
        return {
            "bearing": self.bearing,
            "distance_m": self.distance_m,
            "as3959_class": self.as3959_class.value,
            "slope_deg": self.slope_deg,
            "lat": self.lat,
            "lon": self.lon,
        }


@dataclass(frozen=True)
class AssessmentResult:
    """The complete screening result for one address."""

    address: str
    coordinate: Coordinate
    bushfire_prone_land: bool
    bfpl_attributes: dict[str, Any] | None
    slope_by_bearing_deg: dict[str, float]
    classified_veg_found: list[VegetationFinding]
    governing_case: GoverningCase | None
    estimated_bal: BalRating
    fdi: int = FDI
    disclaimer: str = SCREENING_DISCLAIMER

    def to_dict(self) -> dict[str, Any]:
        """Reproduce the original public JSON shape, key-for-key and in order."""
        return {
            "address": self.address,
            "coordinate": self.coordinate.to_dict(),
            "bushfire_prone_land": self.bushfire_prone_land,
            "bfpl_attributes": self.bfpl_attributes,
            "input_1_FDI": self.fdi,
            "input_4_slope_by_bearing_deg": self.slope_by_bearing_deg,
            "classified_veg_found": [v.to_dict() for v in self.classified_veg_found],
            "governing_case": (
                self.governing_case.to_dict() if self.governing_case else None
            ),
            "ESTIMATED_BAL": self.estimated_bal.value,
            "_disclaimer": self.disclaimer,
        }
