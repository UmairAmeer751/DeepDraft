PLATFORM_RULES = {
    "x": {"hard_max_chars": 280, "max_hashtags": 3},
    "linkedin": {"hard_max_chars": 3000, "target_chars": (300, 1300), "max_hashtags": 5},
    "instagram": {"hard_max_chars": 2200, "max_hashtags": 15},
}


def describe_rules(platform: str) -> str:
    """Return a human-readable rule summary line for the given platform."""
    rules = PLATFORM_RULES[platform]
    line = (
        f"- {platform}: max {rules['hard_max_chars']} characters including hashtags; "
        f"max {rules['max_hashtags']} hashtags"
    )
    if "target_chars" in rules:
        low, high = rules["target_chars"]
        line += f"; aim for {low}-{high} characters"
    return line


import re

from app.schemas.generation import FormatCheck

HARD_RULES = {"not_empty", "max_chars", "hashtag_count", "no_prohibited_phrase"}
STOPWORDS = {
    "the",
    "and",
    "for",
    "any",
    "our",
    "your",
    "you",
    "this",
    "that",
    "with",
    "from",
    "are",
    "now",
    "all",
}


def normalize_post(text: str, hashtags: list[str]) -> tuple[str, list[str]]:
    """Normalize hashtags and strip matching trailing hashtags from text."""
    seen: set[str] = set()
    norm_hashtags: list[str] = []
    for raw in hashtags:
        tag = raw.strip()
        if not tag:
            continue
        if not tag.startswith("#"):
            tag = f"#{tag}"
        if tag == "#":
            continue
        key = tag.lower()
        if key not in seen:
            seen.add(key)
            norm_hashtags.append(tag)

    cleaned = text.strip()
    while cleaned:
        match = re.search(r"(?:^|\s)(#\S+)$", cleaned)
        if not match or match.group(1).lower() not in seen:
            break
        cleaned = cleaned[: match.start(1)].rstrip()

    return cleaned.strip(), norm_hashtags


def compose_post(text: str, hashtags: list[str]) -> str:
    """Combine post text and hashtags into the final post string."""
    if not hashtags:
        return text
    return f"{text}\n\n{' '.join(hashtags)}"


def char_count(text: str, hashtags: list[str]) -> int:
    """Return the character length of the composed post."""
    return len(compose_post(text, hashtags))


def run_checks(
    platform: str,
    text: str,
    hashtags: list[str],
    prohibited_phrases: list[str],
    cta: str,
    detected_mode: str | None = None,
    requested_mode: str | None = None,
) -> list[FormatCheck]:
    """Run deterministic format and constraint checks for a generated post."""
    rules = PLATFORM_RULES[platform]
    full_text = compose_post(text, hashtags)

    checks: list[FormatCheck] = []

    is_non_empty = bool(text.strip())
    checks.append(
        FormatCheck(
            rule="not_empty",
            passed=is_non_empty,
            detail="ok" if is_non_empty else "empty text",
        )
    )

    n_chars = len(full_text)
    max_chars = rules["hard_max_chars"]
    checks.append(
        FormatCheck(
            rule="max_chars",
            passed=n_chars <= max_chars,
            detail=f"{n_chars}/{max_chars}",
        )
    )

    n_tags = len(hashtags)
    max_tags = rules["max_hashtags"]
    checks.append(
        FormatCheck(
            rule="hashtag_count",
            passed=n_tags <= max_tags,
            detail=f"{n_tags}/{max_tags}",
        )
    )

    found_phrases: list[str] = []
    for phrase in prohibited_phrases:
        if not phrase or not phrase.strip():
            continue
        pattern = rf"(?<!\w){re.escape(phrase)}(?!\w)"
        if re.search(pattern, full_text, re.IGNORECASE):
            found_phrases.append(phrase)
    checks.append(
        FormatCheck(
            rule="no_prohibited_phrase",
            passed=not found_phrases,
            detail="none found" if not found_phrases else f"found: {', '.join(found_phrases)}",
        )
    )

    if not cta or not cta.strip():
        checks.append(FormatCheck(rule="cta_present", passed=True, detail="no CTA in brief"))
    else:
        content_words = [
            w
            for w in re.findall(r"[^\W_]+", cta.lower())
            if len(w) >= 3 and w not in STOPWORDS
        ]
        lower_text = text.lower()
        matches = sum(1 for w in content_words if w in lower_text)
        cta_ok = matches * 2 >= len(content_words)
        checks.append(
            FormatCheck(
                rule="cta_present",
                passed=cta_ok,
                detail="CTA found" if cta_ok else "CTA not found",
            )
        )

    if detected_mode is not None:
        checks.append(
            FormatCheck(
                rule="language_mode_match",
                passed=detected_mode == requested_mode,
                detail=f"detected {detected_mode}",
            )
        )

    return checks


def has_hard_failure(checks: list[FormatCheck]) -> bool:
    """Return True if any hard rule check failed."""
    return any(not c.passed and c.rule in HARD_RULES for c in checks)


def failure_reasons(checks: list[FormatCheck]) -> str:
    """Return a semicolon-separated summary of failed hard checks."""
    return "; ".join(f"{c.rule}: {c.detail}" for c in checks if not c.passed and c.rule in HARD_RULES)
