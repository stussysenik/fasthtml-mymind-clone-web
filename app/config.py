"""Runtime configuration. Read once at import; fail fast on a missing API base.

This repo is a thin client — its *only* outbound dependency is the URL of the
shared `mymind-api`. There are no database credentials here by design.
"""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


class ConfigError(RuntimeError):
    """Raised at startup when required configuration is absent."""


@dataclass(frozen=True)
class Config:
    api_base: str
    session_secret: str
    secure_cookies: bool


def _load() -> Config:
    api_base = os.environ.get("MYMIND_API_BASE", "").strip().rstrip("/")
    if not api_base:
        raise ConfigError(
            "MYMIND_API_BASE is unset. This thin client cannot start without the "
            "shared mymind-api URL. Copy .env.example to .env and set it."
        )

    # A signed-cookie secret is required to keep sessions honest. In dev we mint an
    # ephemeral one (sessions drop on restart); production MUST supply a stable value.
    session_secret = os.environ.get("SESSION_SECRET", "").strip()
    if not session_secret:
        session_secret = secrets.token_hex(32)

    # Secure cookies everywhere except explicit local dev over plain http.
    secure_cookies = os.environ.get("INSECURE_COOKIES", "").strip().lower() not in (
        "1",
        "true",
        "yes",
    )

    return Config(
        api_base=api_base,
        session_secret=session_secret,
        secure_cookies=secure_cookies,
    )


config = _load()
