"""API routes for PassForge."""

import secrets
import string

from fastapi import APIRouter, HTTPException

from app.schemas.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    GenerateRequest,
    GenerateResponse,
)
from app.services.entropy import charset_size, crack_time_display, entropy_bits
from app.services.patterns import detect_all
from app.services.scoring import build_feedback, compute_grade, compute_score

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest):
    pw = req.password
    ent = entropy_bits(pw)
    flags = detect_all(pw)
    score = compute_score(ent, flags)
    issues, suggestions = build_feedback(pw, ent, flags)

    return AnalyzeResponse(
        score=score,
        grade=compute_grade(score),
        entropy_bits=round(ent, 1),
        crack_time_display=crack_time_display(ent),
        charset_size=charset_size(pw),
        issues=issues,
        suggestions=suggestions,
        pattern_flags=sorted(flags),  # stable output
    )


@router.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    pool = string.ascii_lowercase

    if req.use_uppercase:
        pool += string.ascii_uppercase
    if req.use_digits:
        pool += string.digits
    if req.use_symbols:
        pool += "!@#$%^&*()-_=+[]{};"

    if req.exclude_ambiguous:
        ambiguous = set("0O1lI|")
        pool = "".join(c for c in pool if c not in ambiguous)

    if len(pool) < 10:
        raise HTTPException(status_code=400, detail="Too few character types selected.")

    # Guarantee at least one character from each requested class
    guaranteed: list[str] = [secrets.choice(string.ascii_lowercase)]
    if req.use_uppercase:
        guaranteed.append(secrets.choice(string.ascii_uppercase))
    if req.use_digits:
        guaranteed.append(secrets.choice(string.digits))
    if req.use_symbols:
        guaranteed.append(secrets.choice("!@#$%^&*()-_=+[];"))

    remaining_len = req.length - len(guaranteed)
    rest = [secrets.choice(pool) for _ in range(remaining_len)]

    chars = guaranteed + rest
    # Fisher‑Yates shuffle
    for i in range(len(chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        chars[i], chars[j] = chars[j], chars[i]

    password = "".join(chars)
    ent = entropy_bits(password)
    flags = detect_all(password)
    score = compute_score(ent, flags)

    return GenerateResponse(
        password=password,
        entropy_bits=round(ent, 1),
        score=score,
    )
