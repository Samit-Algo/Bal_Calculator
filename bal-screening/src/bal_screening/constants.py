"""Fixed constants: external endpoints, geometry, bearings, sample steps, FDI.

Every value here is moved verbatim from the original prototype. DO NOT change a URL,
a request parameter, or a numeric constant — outputs must remain identical.
"""

from __future__ import annotations

# ----------------------------------------------------------------------
# Official / public endpoints (verified live, NSW)
# ----------------------------------------------------------------------
NOMINATIM = "https://nominatim.openstreetmap.org/search"
# Official NSW G-NAF address points (DCS Spatial Services) — same source Trees Near Me uses.
NSW_ADDRESSPOINT = (
    "https://portal.spatial.nsw.gov.au/server/rest/services/"
    "NSW_Geocoded_Addressing_Theme/MapServer/1/query"
)
SVTM_MAPSERVER = (
    "https://mapprod3.environment.nsw.gov.au/arcgis/rest/services/"
    "VIS/SVTM_NSW_Extant_PCT/MapServer"
)
BFPL_MAPSERVER = (
    "https://mapprod3.environment.nsw.gov.au/arcgis/rest/services/Fire/BFPL/MapServer"
)
ELEVATION = "https://api.opentopodata.org/v1/srtm30m"

# ----------------------------------------------------------------------
# INPUT 1 — Fire Danger Index: hardcoded (NSW = 100), AS 3959 Table 2.1
# ----------------------------------------------------------------------
FDI = 100

# ----------------------------------------------------------------------
# Geometry / sampling
# ----------------------------------------------------------------------
# WGS-84 equatorial radius (metres) used by the flat-earth offset approximation.
EARTH_RADIUS_M = 6378137.0

# Eight compass bearings (degrees clockwise from north). Insertion order is significant:
# it defines the order of slope sampling and of the slope-by-bearing output dict.
BEARINGS: dict[str, int] = {
    "N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SW": 225, "W": 270, "NW": 315,
}

# Distances (metres) walked outward along each bearing when scanning for vegetation.
# AS 3959 only assesses vegetation within 100 m, so the walk stops at 100 m.
STEPS_M: list[int] = [10, 15, 20, 25, 30, 40, 50, 65, 80, 100]

# ----------------------------------------------------------------------
# ArcGIS "identify" request parameters (shared by SVTM raster + BFPL polygon)
# ----------------------------------------------------------------------
# Half-width (degrees) of the tiny map extent sent with each identify request.
ARCGIS_IDENTIFY_HALF_EXTENT_DEG = 0.01
ARCGIS_SR = 4326
ARCGIS_TOLERANCE = 2
ARCGIS_IMAGE_DISPLAY = "600,550,96"

# ----------------------------------------------------------------------
# Screening disclaimer — appears verbatim in every result's `_disclaimer`.
# ----------------------------------------------------------------------
SCREENING_DISCLAIMER = (
    "Indicative screening estimate. Verify thresholds against AS 3959; "
    "a certified BAL requires a BPAD-accredited site assessment."
)
