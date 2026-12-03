"""Tests for MockPublisher (U10). No network, no database."""
import pytest

from app.services.publishing.mock_publisher import MockPublisher
from app.services.publishing.base import PublishResult


@pytest.fixture()
def publisher() -> MockPublisher:
    return MockPublisher()


class TestMockPublisherAlwaysSimulated:
    def test_status_is_simulated(self, publisher):
        result = publisher.publish(1, "linkedin", "Hello LinkedIn")
        assert result.status == "simulated"

    def test_provider_is_mock(self, publisher):
        result = publisher.publish(2, "instagram", "Hello Instagram")
        assert result.provider == "mock"

    def test_message_mentions_simulated(self, publisher):
        result = publisher.publish(3, "x", "Hello X")
        assert "simulated" in result.message.lower()

    def test_message_never_contains_published(self, publisher):
        post_ids = [1, 2, 3]
        for post_id, platform in zip(post_ids, ("linkedin", "instagram", "x")):
            result = publisher.publish(post_id, platform, "text")
            assert "published" not in result.message.lower()


class TestMockPublisherIdempotency:
    def test_second_call_returns_same_result(self, publisher):
        r1 = publisher.publish(10, "linkedin", "first call")
        r2 = publisher.publish(10, "linkedin", "second call")
        assert r1.status == r2.status
        assert r1.provider == r2.provider
        assert r1.external_id == r2.external_id
        assert r1.message == r2.message
        assert r1.created_at == r2.created_at

    def test_different_posts_get_different_external_ids(self, publisher):
        r1 = publisher.publish(20, "linkedin", "post A")
        r2 = publisher.publish(21, "instagram", "post B")
        assert r1.external_id != r2.external_id


class TestMockPublisherValidation:
    def test_unknown_platform_raises_value_error(self, publisher):
        with pytest.raises(ValueError, match="not supported"):
            publisher.publish(99, "tiktok", "some text")

    def test_all_valid_platforms_accepted(self, publisher):
        for idx, platform in enumerate(("linkedin", "instagram", "x")):
            result = publisher.publish(idx + 100, platform, "text")
            assert result.status == "simulated"


class TestMockPublisherResultType:
    def test_result_is_publish_result(self, publisher):
        result = publisher.publish(50, "linkedin", "text")
        assert isinstance(result, PublishResult)

    def test_created_at_is_datetime(self, publisher):
        from datetime import datetime
        result = publisher.publish(51, "instagram", "text")
        assert isinstance(result.created_at, datetime)
