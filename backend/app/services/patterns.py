"""
Password pattern-detection logic.

Each detector is a small, independently testable function that returns a
boolean.  _detect_all() collects them into a set of flag strings that the
scorer and issue-builder consume.
"""

from __future__ import annotations

import re

from app.data.dictionaries import COMMON_PASSWORDS, KEYBOARD_WALKS, LEET_MAP

# Compiled regexes
_RE_REPEATED_CHARS = re.compile(r"(.)\1{2,}")
_RE_SEQUENTIAL_DIGITS = re.compile(r"\d{3,}")
_RE_YEAR = re.compile(r"(19|20)\d{2}")


# ---------------------------------------------------------------------------
# Individual detectors (each returns True when the pattern IS present)
# ---------------------------------------------------------------------------


def has_repeated_chars(password: str) -> bool:
    """Three or more consecutive identical characters."""
    return bool(_RE_REPEATED_CHARS.search(password))


def has_sequential_digits(password: str) -> bool:
    """A run of 3+ digits where each digit is exactly +1 of the previous."""
    for chunk in _RE_SEQUENTIAL_DIGITS.findall(password):
        if all(int(chunk[i + 1]) == int(chunk[i]) + 1 for i in range(len(chunk) - 1)):
            return True
    return False


def has_keyboard_walk(password: str) -> bool:
    """Password (lowercased) contains a known keyboard-walk substring."""
    lower = password.lower()
    return any(walk in lower for walk in KEYBOARD_WALKS)


def is_common_password(password: str) -> bool:
    """Password (lowercased) is in the common/breached-password list."""
    return password.lower() in COMMON_PASSWORDS


def is_common_password_leet(password: str) -> bool:
    """
    Lowercased password, with leet substitutions reversed, is common.
    Catches trivial variants like p@ssw0rd → password.
    Only flags this when the password is *not* already flagged as directly
    common (avoids double-counting in scoring).
    """
    de_leeted = password.lower().translate(LEET_MAP)
    return de_leeted in COMMON_PASSWORDS and not is_common_password(password)


def has_year_pattern(password: str) -> bool:
    """Contains a 4-digit year (1900-2099)."""
    return bool(_RE_YEAR.search(password))


def is_letters_only(password: str) -> bool:
    return password.isalpha()


def is_digits_only(password: str) -> bool:
    return password.isdigit()


# ---------------------------------------------------------------------------
# Aggregate detector
# ---------------------------------------------------------------------------


def detect_all(password: str) -> frozenset[str]:
    """
    Run all detectors and return a frozenset of flag strings.
    Callers should treat this set as read-only.
    """
    flags: set[str] = set()

    if has_repeated_chars(password):
        flags.add("repeated_chars")
    if has_sequential_digits(password):
        flags.add("sequential_digits")
    if has_keyboard_walk(password):
        flags.add("keyboard_walk")
    if is_common_password(password):
        flags.add("common_password")
    if is_common_password_leet(password):
        flags.add("common_word_leet")
    if has_year_pattern(password):
        flags.add("contains_year")
    if is_letters_only(password):
        flags.add("letters_only")
    if is_digits_only(password):
        flags.add("digits_only")

    return frozenset(flags)
