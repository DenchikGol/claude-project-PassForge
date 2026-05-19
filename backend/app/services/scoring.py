"""
Password scoring: translates entropy + pattern flags into a 0-100 score,
a letter grade, a list of actionable issues, and improvement suggestions.
"""

from __future__ import annotations

import re

from app.schemas.schemas import PasswordIssue

# Compiled once
_RE_UPPERCASE = re.compile(r"[A-Z]")
_RE_SYMBOL = re.compile(r"[!@#$%^&*()\-_=+]")

# ---------------------------------------------------------------------------
# Penalty table (applied on top of entropy-derived base score)
# ---------------------------------------------------------------------------
_PENALTIES: dict[str, int] = {
    "common_password": 60,
    "common_word_leet": 50,
    "keyboard_walk": 30,
    "digits_only": 25,
    "letters_only": 10,
    "repeated_chars": 10,
    "sequential_digits": 10,
    "contains_year": 5,
}

# Entropy bits → score: 80 bits maps to 100 points (linear, clamped)
_ENTROPY_SCALE: float = 80.0


def compute_score(entropy: float, flags: frozenset[str]) -> int:
    """
    Map *entropy* bits to 0-100 then subtract penalties for detected patterns.
    Result is always clamped to [0, 100].
    """
    base = min(100, int(entropy / _ENTROPY_SCALE * 100))
    penalty = sum(_PENALTIES.get(f, 0) for f in flags)
    return max(0, min(100, base - penalty))


def compute_grade(score: int) -> str:
    if score >= 90:
        return "A+"
    if score >= 75:
        return "A"
    if score >= 60:
        return "B"
    if score >= 45:
        return "C"
    if score >= 25:
        return "D"
    return "F"


def build_feedback(
    password: str,
    entropy: float,
    flags: frozenset[str],
) -> tuple[list[PasswordIssue], list[str]]:
    """
    Return (issues, suggestions) derived from the detected flags.

    Issues describe specific weaknesses; suggestions are positive actions.
    Both lists are deduplicated and ordered by importance.
    """
    issues: list[PasswordIssue] = []
    suggestions: list[str] = []
    length = len(password)

    # ── Breach / dictionary ──────────────────────────────────────────────────
    if "common_password" in flags or "common_word_leet" in flags:
        issues.append(
            PasswordIssue(
                code="common_password",
                message="This password (or a trivial variation) appears in common breach lists.",
                severity="error",
            )
        )
        suggestions.append(
            "Choose a password that is not based on dictionary words or common phrases."
        )

    # ── Length ───────────────────────────────────────────────────────────────
    if length < 8:
        issues.append(
            PasswordIssue(
                code="too_short",
                message=f"Password is only {length} characters — far too short.",
                severity="error",
            )
        )
        suggestions.append("Use at least 12 characters; 16+ is strongly recommended.")
    elif length < 12:
        issues.append(
            PasswordIssue(
                code="short",
                message=f"Password length ({length}) is below the recommended minimum of 12.",
                severity="warning",
            )
        )
        suggestions.append("Increase length to at least 12 characters.")

    # ── Pattern issues ───────────────────────────────────────────────────────
    if "repeated_chars" in flags:
        issues.append(
            PasswordIssue(
                code="repeated_chars",
                message="Contains three or more consecutive identical characters.",
                severity="warning",
            )
        )
        suggestions.append(
            "Avoid repeating the same character multiple times in a row."
        )

    if "sequential_digits" in flags:
        issues.append(
            PasswordIssue(
                code="sequential_digits",
                message="Contains a sequential number run (e.g. 123, 456).",
                severity="warning",
            )
        )

    if "keyboard_walk" in flags:
        issues.append(
            PasswordIssue(
                code="keyboard_walk",
                message="Contains a predictable keyboard pattern (e.g. qwerty, asdf).",
                severity="error",
            )
        )
        suggestions.append("Replace keyboard-pattern sequences with random characters.")

    if "contains_year" in flags:
        issues.append(
            PasswordIssue(
                code="contains_year",
                message="Contains what looks like a year. Attackers try common years first.",
                severity="info",
            )
        )

    # ── Character class diversity ─────────────────────────────────────────────
    if "letters_only" in flags:
        issues.append(
            PasswordIssue(
                code="letters_only",
                message="Password uses only letters — add digits and symbols.",
                severity="warning",
            )
        )
        suggestions.append("Mix in digits and at least one symbol to increase entropy.")

    if "digits_only" in flags:
        issues.append(
            PasswordIssue(
                code="digits_only",
                message="Password uses only digits — extremely easy to brute-force.",
                severity="error",
            )
        )
        suggestions.append("Use a mix of letters, digits, and symbols.")

    if not _RE_UPPERCASE.search(password) and length >= 8:
        suggestions.append("Add uppercase letters to expand your character set.")

    if not _RE_SYMBOL.search(password) and length >= 8:
        suggestions.append(
            "Add symbols such as !, @, #, $ to greatly increase strength."
        )

    # ── Entropy-based catch-all ───────────────────────────────────────────────
    if entropy < 28:
        suggestions.append(
            "This password could be cracked almost instantly. Start fresh."
        )
    elif entropy < 50:
        suggestions.append(
            "Consider using a passphrase of 4+ random words for memorability and high entropy."
        )

    # Deduplicate suggestions while preserving insertion order
    seen: set[str] = set()
    deduped: list[str] = []
    for s in suggestions:
        if s not in seen:
            seen.add(s)
            deduped.append(s)

    return issues, deduped
