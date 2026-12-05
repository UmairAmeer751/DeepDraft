import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.schemas.generation import FormatCheck, Score, ScoreDimension
from app.services.format_rules import HARD_RULES, STOPWORDS

SIMILARITY_CAP = 0.5


def _content_words(s: str) -> set[str]:
    return {
        w
        for w in re.findall(r"[^\W_]+", s.lower())
        if len(w) >= 3 and w not in STOPWORDS
    }


def style_similarity(text: str, example_texts: list[str]) -> float:
    """Compute max character n-gram cosine similarity between text and brand examples."""
    examples = [ex for ex in example_texts if ex and ex.strip()]
    if not text or not text.strip() or not examples:
        return 0.0

    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True)
    matrix = vectorizer.fit_transform([text] + examples)
    sims = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
    return round(float(sims.max()), 4)


def score_post(
    text: str,
    hashtags: list[str],
    checks: list[FormatCheck],
    requested_mode: str,
    detected_mode: str,
    cta: str,
    key_message: str,
    example_texts: list[str],
) -> Score:
    """Compute an experimental 0-100 consistency score across five dimensions."""
    by_rule = {c.rule: c for c in checks}

    prohibited_check = by_rule.get("no_prohibited_phrase")
    if prohibited_check is None or prohibited_check.passed:
        prohibited_score = 20.0
        prohibited_expl = "No prohibited phrases found"
    else:
        prohibited_score = 0.0
        prohibited_expl = f"Contains prohibited phrase(s): {prohibited_check.detail}"

    hard_checks = [c for c in checks if c.rule in HARD_RULES]
    if not hard_checks:
        passed_hard = 0
        total_hard = 0
        format_score = 20.0
    else:
        passed_hard = sum(1 for c in hard_checks if c.passed)
        total_hard = len(hard_checks)
        format_score = round(20.0 * passed_hard / total_hard, 1)
    format_expl = f"{passed_hard}/{total_hard} hard format checks passed"

    if detected_mode == requested_mode:
        lang_score = 15.0
    elif requested_mode == "roman_ur" and detected_mode == "mixed":
        lang_score = 7.5
    else:
        lang_score = 0.0
    lang_expl = f"Detected {detected_mode}, requested {requested_mode}"

    cta_check = by_rule.get("cta_present")
    cta_covered = (not cta or not cta.strip()) or (
        cta_check is not None and cta_check.passed
    )
    km_words = _content_words(key_message)
    lower_text = text.lower()
    km_covered = bool(km_words) and (
        sum(1 for w in km_words if w in lower_text) * 2 >= len(km_words)
    )
    brief_score = round(
        (7.5 if cta_covered else 0.0) + (7.5 if km_covered else 0.0), 1
    )
    parts = [
        ("CTA present" if (cta and cta.strip()) else "no CTA required")
        if cta_covered
        else "CTA missing",
        "key message covered" if km_covered else "key message missing",
    ]
    brief_expl = "; ".join(parts)

    non_empty_examples = [ex for ex in example_texts if ex and ex.strip()]
    if not non_empty_examples:
        sim_score = 0.0
        sim_expl = "No brand examples to compare"
    else:
        sim = style_similarity(text, non_empty_examples)
        sim_score = round(30.0 * min(sim / SIMILARITY_CAP, 1.0), 1)
        sim_expl = f"Highest wording similarity to brand examples: {sim:.2f}"

    dimensions = [
        ScoreDimension(
            name="prohibited_phrases",
            score=prohibited_score,
            max=20.0,
            explanation=prohibited_expl,
        ),
        ScoreDimension(
            name="platform_format",
            score=format_score,
            max=20.0,
            explanation=format_expl,
        ),
        ScoreDimension(
            name="language_mode_match",
            score=lang_score,
            max=15.0,
            explanation=lang_expl,
        ),
        ScoreDimension(
            name="brief_coverage",
            score=brief_score,
            max=15.0,
            explanation=brief_expl,
        ),
        ScoreDimension(
            name="style_similarity",
            score=sim_score,
            max=30.0,
            explanation=sim_expl,
        ),
    ]

    total = round(sum(d.score for d in dimensions), 1)
    return Score(total=total, status="experimental", dimensions=dimensions)
