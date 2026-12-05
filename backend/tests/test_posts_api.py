from app.api.routes_generation import get_llm_provider
from app.main import app
from app.models.generation import PostRevision
from app.services.format_rules import char_count
from app.services.llm.mock_provider import MockProvider


def _setup_x_post(client) -> tuple[int, dict]:
    brand_resp = client.post(
        "/api/brands",
        json={
            "name": "Edit Cafe (fictional demo)",
            "industry": "Food",
            "audience": "Students",
            "tone": ["warm"],
            "language_preference": "en",
            "prohibited_phrases": ["cheapest"],
            "example_posts": [{"platform": "x", "text": "Chai time!"}],
        },
    )
    assert brand_resp.status_code in (200, 201)
    brand_id = brand_resp.json()["id"]

    camp_resp = client.post(
        "/api/campaigns",
        json={
            "brand_id": brand_id,
            "topic": "Winter menu",
            "objective": "awareness",
            "key_message": "New winter drinks from 1 Dec",
            "cta": "Visit any branch this weekend",
            "platforms": ["linkedin", "instagram", "x"],
            "language_mode": "en",
        },
    )
    assert camp_resp.status_code in (200, 201)
    campaign_id = camp_resp.json()["id"]

    app.dependency_overrides[get_llm_provider] = lambda: MockProvider()
    try:
        gen_resp = client.post(f"/api/campaigns/{campaign_id}/generate")
    finally:
        app.dependency_overrides.pop(get_llm_provider, None)

    assert gen_resp.status_code == 200
    x_post = next(p for p in gen_resp.json()["posts"] if p["platform"] == "x")
    return campaign_id, x_post


def test_patch_post_prohibited_phrase_and_revision(client, db_session):
    _, x_post = _setup_x_post(client)
    post_id = x_post["id"]
    original_text = x_post["text"]
    new_text = "The cheapest chai in town. Visit any branch this weekend!"

    resp = client.patch(f"/api/posts/{post_id}", json={"text": new_text})
    assert resp.status_code == 200
    data = resp.json()
    assert data["edited"] is True
    assert data["text"] == new_text
    assert data["char_count"] == char_count(data["text"], data["hashtags"])

    checks = {c["rule"]: c for c in data["format_checks"]}
    assert checks["no_prohibited_phrase"]["passed"] is False

    dims = {d["name"]: d for d in data["score"]["dimensions"]}
    assert dims["prohibited_phrases"]["score"] == 0.0
    assert data["score"]["status"] == "experimental"

    revisions = (
        db_session.query(PostRevision).filter(PostRevision.post_id == post_id).all()
    )
    assert len(revisions) == 1
    assert revisions[0].previous_text == original_text


def test_patch_hashtags_only(client, db_session):
    _, x_post = _setup_x_post(client)
    post_id = x_post["id"]
    original_text = x_post["text"]

    resp = client.patch(
        f"/api/posts/{post_id}",
        json={"hashtags": ["Lahore", "#lahore", "WinterMenu"]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["text"] == original_text
    assert data["hashtags"] == ["#Lahore", "#WinterMenu"]


def test_two_patches_create_two_revisions(client, db_session):
    _, x_post = _setup_x_post(client)
    post_id = x_post["id"]

    r1 = client.patch(f"/api/posts/{post_id}", json={"text": "First edit. Visit any branch!"})
    assert r1.status_code == 200
    r2 = client.patch(f"/api/posts/{post_id}", json={"text": "Second edit. Visit any branch!"})
    assert r2.status_code == 200

    revisions = (
        db_session.query(PostRevision).filter(PostRevision.post_id == post_id).all()
    )
    assert len(revisions) == 2


def test_patch_urdu_on_english_post_fails_language_check(client, db_session):
    _, x_post = _setup_x_post(client)
    post_id = x_post["id"]

    resp = client.patch(
        f"/api/posts/{post_id}",
        json={"text": "سردی آ گئی ہے اور گرم چائے تیار ہے۔"},
    )
    assert resp.status_code == 200
    checks = {c["rule"]: c for c in resp.json()["format_checks"]}
    assert checks["language_mode_match"]["passed"] is False


def test_patch_updates_campaign_latest_run_and_export(client, db_session):
    campaign_id, x_post = _setup_x_post(client)
    post_id = x_post["id"]
    edited_text = "Fresh winter chai at every branch this weekend!"

    patch_resp = client.patch(f"/api/posts/{post_id}", json={"text": edited_text})
    assert patch_resp.status_code == 200

    camp_resp = client.get(f"/api/campaigns/{campaign_id}")
    assert camp_resp.status_code == 200
    latest_posts = camp_resp.json()["latest_run"]["posts"]
    updated = next(p for p in latest_posts if p["id"] == post_id)
    assert updated["text"] == edited_text

    export_resp = client.get(f"/api/campaigns/{campaign_id}/export?format=txt")
    assert export_resp.status_code == 200
    assert edited_text in export_resp.text


def test_patch_not_found_and_empty_body(client, db_session):
    not_found = client.patch("/api/posts/999999", json={"text": "Hello"})
    assert not_found.status_code == 404
    assert not_found.json()["detail"]["code"] == "not_found"

    _, x_post = _setup_x_post(client)
    empty_body = client.patch(f"/api/posts/{x_post['id']}", json={})
    assert empty_body.status_code == 422
