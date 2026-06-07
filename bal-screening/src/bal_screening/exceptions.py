"""Custom exception hierarchy for the BAL screening package."""

from __future__ import annotations


class BalError(Exception):
    """Base class for all errors raised by this package."""


class GeocodingError(BalError):
    """Raised when an address cannot be resolved to a coordinate."""


class ExternalServiceError(BalError):
    """Raised when an upstream HTTP service fails or returns an unusable response."""
