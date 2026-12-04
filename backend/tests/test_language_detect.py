import json

from app.services.format_rules import run_checks
from app.services.language_detect import detect_language
from app.services.llm.mock_provider import MockProvider


def test_detect_english():
    assert detect_language("Winter drinks are here. Visit any branch this weekend.") == "en"


def test_detect_urdu():
    assert detect_language("سردی آ گئی، چائے تیار ہے۔ اس ہفتے کے آخر میں آئیں۔") == "ur"


def test_detect_roman_urdu():
    assert detect_language("Sardi aa gayi hai aur chai bhi tayyar hai, aaj hi aayein!") == "roman_ur"


def test_detect_mixed():
    text = "سردی آ گئی ہے اور گرم چائے تیار ہے۔ Winter drinks are here at our cafe today."
    assert detect_language(text) == "mixed"


def test_detect_unknown():
    assert detect_language("") == "unknown"
    assert detect_language("☕ 123") == "unknown"


def test_hashtags_ignored():
    assert detect_language("سردی آ گئی ہے #WinterMenu #Lahore") == "ur"


def test_mock_provider_round_trip():
    provider = MockProvider()
    expected = {
        "en": {"en"},
        "ur": {"ur"},
        "roman_ur": {"roman_ur", "mixed"},
    }
    for mode, allowed in expected.items():
        prompt = f"PLATFORMS: linkedin, instagram, x\nLANGUAGE_MODE: {mode}"
        payload = json.loads(provider.generate(prompt, {}))
        for post in payload["posts"]:
            assert detect_language(post["text"]) in allowed


def test_run_checks_language_mode_mismatch():
    checks = run_checks(
        "x",
        "Hello world",
        [],
        [],
        "",
        detected_mode="en",
        requested_mode="ur",
    )
    by_rule = {c.rule: c for c in checks}
    assert "language_mode_match" in by_rule
    assert by_rule["language_mode_match"].passed is False
