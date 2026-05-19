"""
Pydantic request and response schemas for the PassForge API.
"""

from __future__ import annotations

from pydantic import BaseModel, field_validator

# ---------------------------------------------------------------------------
# Requests
# ---------------------------------------------------------------------------


class AnalyzeRequest(BaseModel):
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not v:
            raise ValueError("Password must not be empty.")
        if len(v) > 256:
            raise ValueError("Password too long (max 256 characters).")
        return v


class GenerateRequest(BaseModel):
    length: int = 20
    use_uppercase: bool = True
    use_digits: bool = True
    use_symbols: bool = True
    exclude_ambiguous: bool = False

    @field_validator("length")
    @classmethod
    def validate_length(cls, v: int) -> int:
        if not (8 <= v <= 128):
            raise ValueError("Length must be between 8 and 128.")
        return v


# ---------------------------------------------------------------------------
# Shared sub-models
# ---------------------------------------------------------------------------


class PasswordIssue(BaseModel):
    """A single detected weakness with severity level."""

    code: str
    message: str
    severity: str  # "error" | "warning" | "info"


# ---------------------------------------------------------------------------
# Responses
# ---------------------------------------------------------------------------


class AnalyzeResponse(BaseModel):
    score: int  # 0–100
    grade: str  # F / D / C / B / A / A+
    entropy_bits: float
    crack_time_display: str
    charset_size: int
    issues: list[PasswordIssue]
    suggestions: list[str]
    pattern_flags: list[str]


class GenerateResponse(BaseModel):
    password: str
    entropy_bits: float
    score: int
