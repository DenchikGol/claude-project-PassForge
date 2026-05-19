"""
Extensible bad-password dictionaries.

To add a new word list, simply extend COMMON_PASSWORDS or KEYBOARD_WALKS.
For large external lists (e.g. HaveIBeenPwned top-1M), load them here and
add the resulting set to COMMON_PASSWORDS at module level.
"""

# ---------------------------------------------------------------------------
# Common / breached passwords
# Extend this set to incorporate larger word lists (rockyou, SecLists, etc.)
# ---------------------------------------------------------------------------
COMMON_PASSWORDS: frozenset[str] = frozenset(
    {
        # Top-20 most frequently breached (HIBP / NordPass 2024 list)
        "123456",
        "password",
        "12345678",
        "qwerty",
        "123456789",
        "12345",
        "1234",
        "111111",
        "1234567",
        "dragon",
        "123123",
        "baseball",
        "iloveyou",
        "trustno1",
        "sunshine",
        "princess",
        "welcome",
        "shadow",
        "superman",
        "michael",
        # Additional common patterns
        "password1",
        "passw0rd",
        "letmein",
        "monkey",
        "master",
        "abc123",
        "login",
        "admin",
        "000000",
        "1234567890",
        "qwerty123",
        "qwertyuiop",
        "1q2w3e4r",
        "pass",
        "test",
        "hello",
        "charlie",
        "donald",
        "password123",
        "654321",
    }
)

# ---------------------------------------------------------------------------
# Keyboard-walk sequences (row-based and numeric)
# Add new layouts (AZERTY, Dvorak, etc.) as needed.
# ---------------------------------------------------------------------------
KEYBOARD_WALKS: tuple[str, ...] = (
    # QWERTY rows – left to right
    "qwertyuiop",
    "qwerty",
    "asdfghjkl",
    "asdfgh",
    "zxcvbnm",
    "zxcvbn",
    # QWERTY diagonal
    "qazwsx",
    "qazwsxedc",
    # Numeric sequences
    "1234567890",
    "123456789",
    "12345678",
    "1234567",
    "123456",
    "12345",
)

# ---------------------------------------------------------------------------
# Leet-speak character substitution map
# Maps common substitutions back to base characters for dictionary lookup.
# ---------------------------------------------------------------------------
LEET_MAP: dict[int, int] = str.maketrans(
    "4@3310$5|!",
    "faeeiosslI",
)
