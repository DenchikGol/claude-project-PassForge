"""
Pure mathematical functions for password entropy and crack-time estimation.
No I/O, no external dependencies beyond stdlib.
"""

from __future__ import annotations

import math
import re

# Regex compiled once at module load
_RE_LOWER = re.compile(r"[a-z]")
_RE_UPPER = re.compile(r"[A-Z]")
_RE_DIGIT = re.compile(r"\d")
_RE_SYMBOL = re.compile(r"[!@#$%^&*()\-_=+\[\]{};:'\",.<>?/\\|`~]")

# Assumed attacker speed: 10 billion guesses / second (high-end GPU cluster)
_GUESSES_PER_SECOND: float = 1e10


def charset_size(password: str) -> int:
    """Return the effective alphabet size used in *password*."""
    size = 0
    if _RE_LOWER.search(password):
        size += 26
    if _RE_UPPER.search(password):
        size += 26
    if _RE_DIGIT.search(password):
        size += 10
    if _RE_SYMBOL.search(password):
        size += 32
    return max(size, 1)


def entropy_bits(password: str) -> float:
    """Shannon entropy assuming uniform random draw from the detected charset."""
    return len(password) * math.log2(charset_size(password))


def crack_time_display(bits: float) -> str:
    """
    Human-readable crack-time estimate at *_GUESSES_PER_SECOND* guesses/sec.

    Uses precomputed second-boundaries to avoid redundant exponentiation.
    """
    seconds = (2.0**bits) / _GUESSES_PER_SECOND

    if seconds < 60:
        return "less than a minute"
    if seconds < 3_600:
        return f"{seconds / 60:.0f} minutes"
    if seconds < 86_400:
        return f"{seconds / 3_600:.1f} hours"
    if seconds < 2_592_000:
        return f"{seconds / 86_400:.1f} days"
    if seconds < 31_536_000:
        return f"{seconds / 2_592_000:.1f} months"
    if seconds < 3_153_600_000:
        return f"{seconds / 31_536_000:.1f} years"

    centuries = seconds / (31_536_000 * 100)
    if centuries > 1e12:
        return "longer than the age of the universe"
    return f"{centuries:.2e} centuries"
