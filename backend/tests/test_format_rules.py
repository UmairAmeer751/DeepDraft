import json
from pathlib import Path

from app.schemas.generation import FormatCheck
from app.services.format_rules import (
    char_count,
    failure_reasons,
    has_hard_failure,
    normalize_post,
    run_checks,
)


def _check_map(checks: list[FormatCheck]) -> dict[str, FormatCheck]:
    return {c.rule: c for c in checks}


def test_x_300_chars_fails_max_chars():
    text = "a" * 300
    checks = run_checks("x", text, [], [], "")
    by_rule = _check_map(checks)
    assert by_rule["max_chars"].passed is False
    assert by_rule["max_chars"].detail == "300/280"
    assert has_hard_failure(checks) is True


def test_x_270_chars_plus_hashtags_exceeds_280():
    text = "a" * 270
    hashtags = ["#chai", "#lahore"]
    checks = run_checks("x", text, hashtags, [], "")
    by_rule = _check_map(checks)
    assert by_rule["max_chars"].passed is False
    assert has_hard_failure(checks) is True


def test_hashtag_count_limits():
    x_checks = run_checks("x", "Hello", ["#a", "#b", "#c", "#d"], [], "")
    assert _check_map(x_checks)["hashtag_count"].passed is False

    li_checks = run_checks("linkedin", "Hello", ["#a", "#b", "#c", "#d", "#e"], [], "")
    assert _check_map(li_checks)["hashtag_count"].passed is True


def test_prohibited_phrase_word_boundaries():
    fail_checks = run_checks("x", "The CHEAPEST chai in town", [], ["cheapest"], "")
    fail_rule = _check_map(fail_checks)["no_prohibited_phrase"]
    assert fail_rule.passed is False
    assert fail_rule.detail == "found: cheapest"

    pass_checks = run_checks("x", "Made cheapestly? No, quality!", [], ["cheapest"], "")
    pass_rule = _check_map(pass_checks)["no_prohibited_phrase"]
    assert pass_rule.passed is True
    assert pass_rule.detail == "none found"


def test_empty_text_fails_not_empty():
    checks = run_checks("x", "   \n  ", [], [], "")
    assert _check_map(checks)["not_empty"].passed is False
    assert _check_map(checks)["not_empty"].detail == "empty text"
    assert has_hard_failure(checks) is True


def test_urdu_script_passes_not_empty():
    checks = run_checks("x", "چائے جنکشن پر خوش آمدید", [], [], "")
    assert _check_map(checks)["not_empty"].passed is True


def test_cta_present():
    cta = "Visit any branch this weekend"
    pass_checks = run_checks("x", "visit our branch this weekend!", [], [], cta)
    assert _check_map(pass_checks)["cta_present"].passed is True
    assert _check_map(pass_checks)["cta_present"].detail == "CTA found"

    fail_checks = run_checks("x", "Try our new menu", [], [], cta)
    assert _check_map(fail_checks)["cta_present"].passed is False
    assert _check_map(fail_checks)["cta_present"].detail == "CTA not found"

    empty_cta_checks = run_checks("x", "Try our new menu", [], [], "")
    assert _check_map(empty_cta_checks)["cta_present"].passed is True
    assert _check_map(empty_cta_checks)["cta_present"].detail == "no CTA in brief"


def test_language_mode_match():
    no_mode_checks = run_checks("x", "Hello world", [], [], "", detected_mode=None, requested_mode="ur")
    assert "language_mode_match" not in _check_map(no_mode_checks)

    mismatch_checks = run_checks("x", "Hello world", [], [], "", detected_mode="en", requested_mode="ur")
    lang_check = _check_map(mismatch_checks)["language_mode_match"]
    assert lang_check.passed is False
    assert lang_check.detail == "detected en"


def test_normalize_post():
    text, tags = normalize_post(
        "Come today! #ChaiJunction #WinterMenu",
        ["ChaiJunction", "#chaijunction", " WinterMenu "],
    )
    assert tags == ["#ChaiJunction", "#WinterMenu"]
    assert text == "Come today!"

    mid_text, mid_tags = normalize_post("We love #Lahore chai", ["Lahore"])
    assert mid_tags == ["#Lahore"]
    assert mid_text == "We love #Lahore chai"


def test_failure_reasons_only_hard_checks():
    checks = [
        FormatCheck(rule="not_empty", passed=False, detail="empty text"),
        FormatCheck(rule="max_chars", passed=True, detail="0/280"),
        FormatCheck(rule="cta_present", passed=False, detail="CTA not found"),
        FormatCheck(rule="language_mode_match", passed=False, detail="detected en"),
        FormatCheck(rule="no_prohibited_phrase", passed=False, detail="found: free"),
    ]
    assert failure_reasons(checks) == "not_empty: empty text; no_prohibited_phrase: found: free"


def test_example_runs_char_count():
    examples_dir = Path(__file__).resolve().parents[2] / "docs" / "examples"
    for filename in ("generation_run.json", "generation_run_ur.json"):
        data = json.loads((examples_dir / filename).read_text(encoding="utf-8"))
        posts = data["posts"] if isinstance(data, dict) and "posts" in data else data
        for post in posts:
            assert char_count(post["text"], post["hashtags"]) == post["char_count"]
