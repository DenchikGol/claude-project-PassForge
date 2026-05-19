# PassForge — Password Intelligence

A password strength analyzer and secure generator, built with FastAPI + HTML/JS frontend.

## Quick start

```bash
docker compose up --build
```

- **Frontend** → http://localhost:3000  
- **API docs**  → http://localhost:8000/docs

## Features

### Analyze tab
- **Entropy calculation** — bits of entropy from actual character-set coverage
- **Pattern detection** — keyboard walks (`qwerty`, `asdf`), sequential digits, repeated chars, common/breached passwords, leet-speak variants (`p@ssw0rd`), year patterns
- **Crack-time estimate** — modelled on 10 billion guesses/second (modern GPU)
- **Graded score** F → A+ with colour-coded meter
- **Actionable issues & suggestions** — severity-tagged (error / warning / info)

### Generate tab
- Cryptographically secure generation via Python `secrets` module
- Configurable: length (8–128), uppercase, digits, symbols, exclude-ambiguous chars
- Guarantees at least one character from each selected class
- Shows live entropy and score for the generated password

## Architecture

```
passforge/
├── backend/
│   ├── Dockerfile                  # Python 3.12 slim, non‑root user
│   ├── requirements.txt
│   └── app/
│       ├── main.py                 # FastAPI app & CORS setup
│       ├── data/
│       │   └── dictionaries.py     # Common passwords, keyboard walks, leet map
│       ├── routers/
│       │   └── api.py              # /health, /analyze, /generate endpoints
│       ├── schemas/
│       │   └── schemas.py          # Pydantic request/response models
│       └── services/
│           ├── entropy.py          # Charset size, entropy, crack‑time display
│           ├── patterns.py         # Weak‑pattern detection
│           └── scoring.py          # Score, grade, issues & suggestions builder
├── frontend/
│   ├── Dockerfile                  # nginx:alpine serving static files
│   ├── nginx.conf                  # Strict CSP, security headers, static fallback
│   └── src/
│       ├── index.html              # UI shell
│       ├── css/
│       │   └── style.css           # All styles
│       └── js/
│           └── app.js              # Tab switching, API calls, rendering
└── docker-compose.yml              # Backend read‑only, no‑new‑privileges, tmpfs
```

## Backend modules
| Module | Responsibility |
|---|---|
| `services/entropy.py` | character‑set size, Shannon entropy, human‑readable crack time |
| `services/patterns.py` | Detect 8+ pattern flags (common passwords, leet, keyboard walks, etc.) |
| `services/scoring.py` | Combine entropy & flags → 0‑100 score, letter grade, issues, suggestions |
| `data/dictionaries.py` |	Wordlists and substitution maps — easy to extend with new breach data | 

## Security measures

| Area | Measure |
|---|---|
| Cryptography | `secrets` module only (never `random`) |
| Storage | Passwords are never stored, logged, or persisted |
| Container | Backend runs as non‑root user with a read‑only filesystem |
| Compose | `no-new-privileges: true` on all containers |
| HTTP | Strict CSP, X‑Frame‑Options DENY, nosniff, Referrer‑Policy no‑referrer |
| XSS prevention | All user‑generated content is escaped via `escHtml()` before `innerHTML` |
| CORS | Explicit origins only (no wildcard) |
| Input | Pydantic validators enforce max length (256) and range constraints |
