"""Identifiers derived from the seed, so a recorded game repeats exactly.

Seeds are small and this code is public, so anyone can recompute an id and check a guess.
Never put an agent, its type or a scenario in the parts of an id that a service can see:
use a neutral value, such as the number of the action.
"""

import hashlib
import json
from uuid import UUID


def derive_id(seed: int, *parts: str | int) -> UUID:
    """Return the same UUID for the same seed and parts."""
    return UUID(bytes=_digest("id", seed, parts)[:16], version=8)


def derive_traceparent(seed: int, *parts: str | int) -> str:
    """Return a sampled W3C `traceparent`: one per action of an agent."""
    digest = _digest("trace", seed, parts)
    return f"00-{digest[:16].hex()}-{digest[16:24].hex()}-01"


def _digest(purpose: str, seed: int, parts: tuple[str | int, ...]) -> bytes:
    if not parts:
        raise ValueError("at least one part is needed")
    # JSON keeps ("ab", "c") apart from ("a", "bc"), and 1 apart from "1"
    return hashlib.sha256(json.dumps([purpose, seed, *parts]).encode()).digest()
