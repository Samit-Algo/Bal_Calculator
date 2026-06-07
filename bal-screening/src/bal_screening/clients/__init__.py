"""HTTP clients for the external services this tool depends on.

A single module-level :class:`requests.Session` is shared by every client so TCP
connections are reused. Its ``User-Agent`` is set once from settings and matches the
original prototype's header exactly.
"""

from __future__ import annotations

import requests

from ..config import settings

# One shared session for the whole process (connection pooling + a single UA header).
SESSION: requests.Session = requests.Session()
SESSION.headers.update({"User-Agent": settings.user_agent})
