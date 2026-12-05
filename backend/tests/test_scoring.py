from app.schemas.generation import FormatCheck
from app.services.scoring import score_post, style_similarity


def _dims(score) -> dict[str, object]:
    return {d.name: d for d in score.dimensions}


def _passing_checks() -> list[FormatCheck]:
    return [
        FormatCheck(rule="not_empty", passed=True, detail="ok"),
        FormatCheck(rule="max_chars", passed=True, detail="50/280"),
        FormatCheck(rule="hashtag_count", passed=True, detail="1/3"),
        FormatCheck(rule="no_prohibited_phrase", passed=True, detail="none found"),
        FormatCheck(rule="cta_present", passed=True, detail="CTA found"),
    ]


def test_deterministic_scoring():
    kwargs = dict(
        text="New winter drinks from 1 Dec! Visit any branch this weekend.",
        hashtags=["#WinterMenu"],
        checks=_passing_checks(),
        requested_mode="en",
        detected_mode="en",
        cta="Visit any branch this weekend",
        key_message="New winter drinks from 1 Dec",
        example_texts=["Warm chai and winter drinks at every branch."],
    )
    first = score_post(**kwargs)
    second = score_post(**kwargs)
    assert first == second


def test_prohibited_phrase_deducts_20():
    passing = score_post(
        text="Great chai today",
        hashtags=[],
        checks=_passing_checks(),
        requested_mode="en",
        detected_mode="en",
        cta="",
        key_message="Great chai",
        example_texts=[],
    )
    failing_checks = [
        c if c.rule != "no_prohibited_phrase" else FormatCheck(rule="no_prohibited_phrase", passed=False, detail="found: cheapest")
        for c in _passing_checks()
    ]
    failing = score_post(
        text="Great chai today",
        hashtags=[],
        checks=failing_checks,
        requested_mode="en",
        detected_mode="en",
        cta="",
        key_message="Great chai",
        example_texts=[],
    )
    assert _dims(failing)["prohibited_phrases"].score == 0.0
    assert passing.total - failing.total == 25.0  # -20 prohibited_phrases, -5 platform_format


def test_style_similarity_identical_and_empty():
    text = "Chai time at our Lahore branch!"
    identical = score_post(
        text=text,
        hashtags=[],
        checks=_passing_checks(),
        requested_mode="en",
        detected_mode="en",
        cta="",
        key_message="Chai time",
        example_texts=[text],
    )
    assert _dims(identical)["style_similarity"].score == 30.0

    no_examples = score_post(
        text=text,
        hashtags=[],
        checks=_passing_checks(),
        requested_mode="en",
        detected_mode="en",
        cta="",
        key_message="Chai time",
        example_texts=[],
    )
    sim_dim = _dims(no_examples)["style_similarity"]
    assert sim_dim.score == 0.0
    assert sim_dim.explanation == "No brand examples to compare"


def test_language_mode_match_scoring():
    mixed_roman = score_post(
        text="Sardi aa gayi",
        hashtags=[],
        checks=_passing_checks(),
        requested_mode="roman_ur",
        detected_mode="mixed",
        cta="",
        key_message="Sardi",
        example_texts=[],
    )
    assert _dims(mixed_roman)["language_mode_match"].score == 7.5

    mismatch = score_post(
        text="Sardi",
        hashtags=[],
        checks=_passing_checks(),
        requested_mode="en",
        detected_mode="ur",
        cta="",
        key_message="Sardi",
        example_texts=[],
    )
    assert _dims(mismatch)["language_mode_match"].score == 0.0


def test_brief_coverage_scoring():
    both = score_post(
        text="Enjoy our new winter drinks today!",
        hashtags=[],
        checks=_passing_checks(),
        requested_mode="en",
        detected_mode="en",
        cta="Visit any branch",
        key_message="New winter drinks from 1 Dec",
        example_texts=[],
    )
    assert _dims(both)["brief_coverage"].score == 15.0

    neither_checks = [
        c if c.rule != "cta_present" else FormatCheck(rule="cta_present", passed=False, detail="CTA not found")
        for c in _passing_checks()
    ]
    neither = score_post(
        text="Hello world",
        hashtags=[],
        checks=neither_checks,
        requested_mode="en",
        detected_mode="en",
        cta="Visit any branch",
        key_message="New winter drinks from 1 Dec",
        example_texts=[],
    )
    assert _dims(neither)["brief_coverage"].score == 0.0


def test_platform_format_partial_hard_checks():
    checks = [
        FormatCheck(rule="not_empty", passed=True, detail="ok"),
        FormatCheck(rule="max_chars", passed=False, detail="300/280"),
        FormatCheck(rule="hashtag_count", passed=False, detail="5/3"),
        FormatCheck(rule="no_prohibited_phrase", passed=True, detail="none found"),
    ]
    score = score_post(
        text="Hello",
        hashtags=[],
        checks=checks,
        requested_mode="en",
        detected_mode="en",
        cta="",
        key_message="Hello",
        example_texts=[],
    )
    assert _dims(score)["platform_format"].score == 10.0


def test_total_bounds_and_dimension_order():
    score = score_post(
        text="New winter drinks from 1 Dec!",
        hashtags=[],
        checks=_passing_checks(),
        requested_mode="en",
        detected_mode="en",
        cta="Visit any branch",
        key_message="New winter drinks from 1 Dec",
        example_texts=["Warm winter drinks at our cafe"],
    )
    assert 0.0 <= score.total <= 100.0
    assert score.total == round(sum(d.score for d in score.dimensions), 1)
    assert [d.name for d in score.dimensions] == [
        "prohibited_phrases",
        "platform_format",
        "language_mode_match",
        "brief_coverage",
        "style_similarity",
    ]


def test_urdu_script_similarity():
    sim = style_similarity(
        "سردی آ گئی ہے اور گرم چائے تیار ہے",
        ["سردی آ گئی ہے، چائے جنکشن پر گرم چائے پیئیں"],
    )
    assert sim > 0.0
