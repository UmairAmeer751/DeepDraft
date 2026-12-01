from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.brand import Brand


def _sample_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "name": "Chai Junction",
        "industry": "Food & beverage",
        "audience": "Students and young professionals in Lahore",
        "tone": ["warm", "playful"],
        "language_preference": "roman_ur",
        "guidelines": "Short sentences. Mention Lahore. Max 2 emojis.",
        "prohibited_phrases": ["cheapest", "guaranteed"],
        "example_posts": [
            {
                "platform": "instagram",
                "text": "Barish aur chai = perfect shaam! Aaj hi aayein.",
            }
        ],
    }
    payload.update(overrides)
    return payload


def test_create_brand_returns_201_with_urdu_example_roundtrip(client: TestClient) -> None:
    urdu_text = "بارش اور چائے کا بہترین امتزاج — آج ہی تشریف لائیں!"
    payload = _sample_payload(
        language_preference="mixed",
        example_posts=[
            {"platform": "instagram", "text": urdu_text},
            {"platform": "x", "text": "Hot karak chai now serving till midnight."},
        ],
    )

    response = client.post("/api/brands", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert isinstance(data["id"], int)
    assert data["name"] == payload["name"]
    assert data["industry"] == payload["industry"]
    assert data["audience"] == payload["audience"]
    assert data["tone"] == payload["tone"]
    assert data["language_preference"] == "mixed"
    assert data["guidelines"] == payload["guidelines"]
    assert data["prohibited_phrases"] == payload["prohibited_phrases"]
    assert "created_at" in data and "updated_at" in data
    assert len(data["example_posts"]) == 2
    assert data["example_posts"][0]["platform"] == "instagram"
    assert data["example_posts"][0]["text"] == urdu_text
    assert [ex["id"] for ex in data["example_posts"]] == sorted(
        ex["id"] for ex in data["example_posts"]
    )


def test_get_brand_omitted_and_null_guidelines_return_empty_string(
    client: TestClient,
    db_session: Session,
) -> None:
    payload = _sample_payload()
    del payload["guidelines"]

    created = client.post("/api/brands", json=payload)
    assert created.status_code == 201
    brand_id = created.json()["id"]

    fetched = client.get(f"/api/brands/{brand_id}")
    assert fetched.status_code == 200
    assert fetched.json()["guidelines"] == ""

    null_guidelines_brand = Brand(
        name="Null Guidelines Brand",
        industry="Retail",
        audience="Shoppers",
        tone=[],
        language_preference="en",
        guidelines=None,
        prohibited_phrases=[],
    )
    db_session.add(null_guidelines_brand)
    db_session.commit()

    fetched_null = client.get(f"/api/brands/{null_guidelines_brand.id}")
    assert fetched_null.status_code == 200
    assert fetched_null.json()["guidelines"] == ""


def test_list_brands_returns_summaries_newest_first(client: TestClient) -> None:
    first = client.post(
        "/api/brands",
        json=_sample_payload(
            name="First Brand",
            example_posts=[{"platform": "x", "text": "First example"}],
        ),
    )
    second = client.post(
        "/api/brands",
        json=_sample_payload(
            name="Second Brand",
            example_posts=[
                {"platform": "instagram", "text": "Example one"},
                {"platform": "linkedin", "text": "Example two"},
            ],
        ),
    )
    assert first.status_code == 201
    assert second.status_code == 201
    first_id = first.json()["id"]
    second_id = second.json()["id"]

    response = client.get("/api/brands")
    assert response.status_code == 200
    items = response.json()
    ids = [item["id"] for item in items]
    assert ids == sorted(ids, reverse=True)
    assert ids.index(second_id) < ids.index(first_id)

    by_id = {item["id"]: item for item in items}
    assert by_id[first_id]["example_count"] == 1
    assert by_id[second_id]["example_count"] == 2
    assert set(by_id[second_id].keys()) == {
        "id",
        "name",
        "industry",
        "language_preference",
        "example_count",
        "created_at",
    }


def test_get_brand_returns_ordered_examples_and_404_when_missing(client: TestClient) -> None:
    created = client.post(
        "/api/brands",
        json=_sample_payload(
            example_posts=[
                {"platform": "linkedin", "text": "First post"},
                {"platform": "x", "text": "Second post"},
            ]
        ),
    )
    assert created.status_code == 201
    brand_id = created.json()["id"]

    fetched = client.get(f"/api/brands/{brand_id}")
    assert fetched.status_code == 200
    examples = fetched.json()["example_posts"]
    assert [ex["text"] for ex in examples] == ["First post", "Second post"]
    assert [ex["id"] for ex in examples] == sorted(ex["id"] for ex in examples)

    missing = client.get("/api/brands/999999")
    assert missing.status_code == 404
    assert missing.json() == {
        "detail": {"code": "not_found", "message": "Brand 999999 not found"}
    }


def test_put_brand_replaces_fields_and_example_posts(client: TestClient) -> None:
    created = client.post(
        "/api/brands",
        json=_sample_payload(
            example_posts=[
                {"platform": "x", "text": "Old post 1"},
                {"platform": "instagram", "text": "Old post 2"},
            ]
        ),
    )
    assert created.status_code == 201
    brand_id = created.json()["id"]
    old_example_ids = {ex["id"] for ex in created.json()["example_posts"]}

    updated_payload = _sample_payload(
        name="Chai Junction Updated",
        industry="Hospitality",
        audience="Families in Islamabad",
        tone=["calm"],
        language_preference="en",
        guidelines="Keep it crisp.",
        prohibited_phrases=["free"],
        example_posts=[{"platform": "linkedin", "text": "New flagship post"}],
    )
    updated = client.put(f"/api/brands/{brand_id}", json=updated_payload)
    assert updated.status_code == 200
    data = updated.json()
    assert data["id"] == brand_id
    assert data["name"] == "Chai Junction Updated"
    assert data["industry"] == "Hospitality"
    assert data["language_preference"] == "en"
    assert len(data["example_posts"]) == 1
    assert data["example_posts"][0]["text"] == "New flagship post"
    assert data["example_posts"][0]["id"] not in old_example_ids

    missing = client.put("/api/brands/999999", json=updated_payload)
    assert missing.status_code == 404
    assert missing.json() == {
        "detail": {"code": "not_found", "message": "Brand 999999 not found"}
    }


def test_put_brand_empty_example_posts_removes_all_examples(client: TestClient) -> None:
    created = client.post(
        "/api/brands",
        json=_sample_payload(
            example_posts=[
                {"platform": "x", "text": "Post A"},
                {"platform": "instagram", "text": "Post B"},
            ]
        ),
    )
    assert created.status_code == 201
    brand_id = created.json()["id"]

    updated = client.put(
        f"/api/brands/{brand_id}",
        json=_sample_payload(example_posts=[]),
    )
    assert updated.status_code == 200
    assert updated.json()["example_posts"] == []

    fetched = client.get(f"/api/brands/{brand_id}")
    assert fetched.status_code == 200
    assert fetched.json()["example_posts"] == []


def test_create_brand_invalid_language_preference_returns_422(client: TestClient) -> None:
    response = client.post(
        "/api/brands",
        json=_sample_payload(language_preference="fr"),
    )
    assert response.status_code == 422


def test_create_brand_eleven_example_posts_returns_422(client: TestClient) -> None:
    too_many = [{"platform": "x", "text": f"Example {i}"} for i in range(11)]
    response = client.post(
        "/api/brands",
        json=_sample_payload(example_posts=too_many),
    )
    assert response.status_code == 422


def test_create_brand_200_char_industry_roundtrips_unchanged(client: TestClient) -> None:
    long_industry = "x" * 200
    created = client.post(
        "/api/brands",
        json=_sample_payload(industry=long_industry),
    )
    assert created.status_code == 201
    brand_id = created.json()["id"]
    assert created.json()["industry"] == long_industry

    fetched = client.get(f"/api/brands/{brand_id}")
    assert fetched.status_code == 200
    assert fetched.json()["industry"] == long_industry
