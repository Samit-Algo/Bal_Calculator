"""Geometry tests for the bearing-offset helper."""

from __future__ import annotations

import math

from bal_screening.geometry import offset


def test_offset_zero_distance_is_identity() -> None:
    assert offset(-33.7, 150.3, 90, 0) == (-33.7, 150.3)


def test_north_increases_latitude_only() -> None:
    lat, lon = offset(-33.7, 150.3, 0, 100)
    assert lat > -33.7
    assert math.isclose(lon, 150.3, abs_tol=1e-9)


def test_east_increases_longitude_only() -> None:
    lat, lon = offset(-33.7, 150.3, 90, 100)
    assert lon > 150.3
    assert math.isclose(lat, -33.7, abs_tol=1e-9)


def test_offset_distance_is_about_right() -> None:
    # 100 m north should move latitude ~0.0009 deg (100 / 111_320).
    lat, _ = offset(-33.7, 150.3, 0, 100)
    assert math.isclose(lat - (-33.7), 100 / 6378137.0 * 180 / math.pi, rel_tol=1e-6)
