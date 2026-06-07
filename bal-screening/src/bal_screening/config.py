"""Runtime settings, overridable via environment variables.

Defaults reproduce the original prototype EXACTLY (same User-Agent, 30 s timeout,
0.15 s inter-request delay, 100 m assessment ring). Only override these via env vars
if you understand the AS 3959 / API-politeness implications.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

# The original hard-coded contact embedded in the User-Agent. Kept as the default so
# the emitted header is byte-for-byte identical unless BAL_USER_AGENT_EMAIL is set.
_DEFAULT_USER_AGENT_EMAIL = "samitalgoexercises2025@gmail.com"


@dataclass(frozen=True)
class Settings:
    """Immutable runtime configuration."""

    user_agent_email: str = _DEFAULT_USER_AGENT_EMAIL
    http_timeout_s: float = 30.0
    request_delay_s: float = 0.15
    ring_distance_m: int = 100

    @property
    def user_agent(self) -> str:
        """HTTP User-Agent. Matches the original ``bal-mvp/0.1 (<email>)`` exactly."""
        return f"bal-mvp/0.1 ({self.user_agent_email})"


def _get_env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw == "":
        return default
    return float(raw)


def _get_env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw == "":
        return default
    return int(raw)


def load_settings() -> Settings:
    """Build :class:`Settings` from the environment, falling back to faithful defaults."""
    return Settings(
        user_agent_email=os.getenv("BAL_USER_AGENT_EMAIL") or _DEFAULT_USER_AGENT_EMAIL,
        http_timeout_s=_get_env_float("BAL_HTTP_TIMEOUT_S", 30.0),
        request_delay_s=_get_env_float("BAL_REQUEST_DELAY_S", 0.15),
        ring_distance_m=_get_env_int("BAL_RING_DISTANCE_M", 100),
    )


# Module-level singleton used across the package.
settings: Settings = load_settings()
