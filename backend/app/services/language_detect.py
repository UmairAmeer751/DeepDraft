import re

ROMAN_URDU_WORDS = frozenset(
    {
        "hai",
        "hain",
        "aur",
        "ka",
        "ki",
        "ke",
        "ko",
        "se",
        "mein",
        "main",
        "nahi",
        "nahin",
        "aap",
        "hum",
        "kya",
        "bhi",
        "yeh",
        "ye",
        "woh",
        "wo",
        "kar",
        "karein",
        "karo",
        "apna",
        "apni",
        "apne",
        "liye",
        "saath",
        "sath",
        "abhi",
        "zaroor",
        "sab",
        "ab",
        "tak",
        "wala",
        "wali",
        "walay",
        "ho",
        "hoga",
        "hogi",
        "aaj",
        "kal",
        "ya",
        "jo",
        "phir",
        "bas",
        "acha",
        "accha",
        "tum",
        "mera",
        "meri",
        "hamara",
        "hamari",
        "ji",
        "raha",
        "rahi",
        "rahe",
        "tha",
        "thi",
        "kuch",
        "bohat",
        "bahut",
    }
)

THRESHOLDS = {
    "ur_min": 0.6,
    "latin_max_urdu": 0.1,
    "roman_min": 0.15,
    "en_max_roman": 0.05,
}


def language_stats(text: str) -> dict[str, float | int]:
    """Compute Urdu script ratio, Roman Urdu word share, and Latin word count."""
    cleaned = re.sub(r"#\S+", "", text)
    urdu_letters = 0
    latin_letters = 0
    for ch in cleaned:
        if "\u0600" <= ch <= "\u06ff" and ch.isalpha():
            urdu_letters += 1
        elif ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            latin_letters += 1

    total_letters = urdu_letters + latin_letters
    urdu_ratio = urdu_letters / total_letters if total_letters else 0.0

    words = [w.lower() for w in re.findall(r"[A-Za-z]+", cleaned)]
    roman_hits = (
        sum(1 for w in words if w in ROMAN_URDU_WORDS) / len(words) if words else 0.0
    )

    return {
        "urdu_ratio": urdu_ratio,
        "roman_hits": roman_hits,
        "latin_words": len(words),
    }


def detect_language(text: str) -> str:
    """Classify text into ur, roman_ur, en, mixed, or unknown."""
    stats = language_stats(text)
    if stats["urdu_ratio"] == 0 and stats["latin_words"] == 0:
        return "unknown"

    urdu_ratio = stats["urdu_ratio"]
    roman_hits = stats["roman_hits"]

    if urdu_ratio >= THRESHOLDS["ur_min"]:
        return "ur"
    if urdu_ratio < THRESHOLDS["latin_max_urdu"] and roman_hits >= THRESHOLDS["roman_min"]:
        return "roman_ur"
    if urdu_ratio < THRESHOLDS["latin_max_urdu"] and roman_hits < THRESHOLDS["en_max_roman"]:
        return "en"
    return "mixed"
