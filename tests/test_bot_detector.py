"""Tests for bot detection."""
import pytest
from radar.bot_detector import BotDetector


@pytest.fixture
def detector() -> BotDetector:
    return BotDetector()


class TestBotDetector:
    def test_detect_new_account_bot(self, detector: BotDetector) -> None:
        score = detector.analyze_account(
            account="spam_bot_123",
            platform="twitter",
            account_age_days=5,
            post_frequency=50.0,
            duplicate_ratio=0.8,
            follower_following_ratio=0.001,
        )
        assert score.is_bot
        assert score.bot_probability > 0.7

    def test_legitimate_account(self, detector: BotDetector) -> None:
        score = detector.analyze_account(
            account="real_trader",
            platform="twitter",
            account_age_days=365,
            post_frequency=2.0,
            duplicate_ratio=0.05,
            follower_following_ratio=1.5,
        )
        assert not score.is_bot

    def test_whitelist(self, detector: BotDetector) -> None:
        detector.add_to_whitelist("verified_user", "twitter")
        assert detector.known_bot_count == 0 or "twitter:verified_user" not in detector._known_bots

    def test_filter_authentic(self, detector: BotDetector) -> None:
        detector.analyze_account("bot1", "twitter", 1, 100, 0.9, 0.001)
        accounts = [
            {"account": "bot1", "platform": "twitter"},
            {"account": "real", "platform": "twitter"},
        ]
        filtered = detector.filter_authentic(accounts)
        assert len(filtered) == 1
        assert filtered[0]["account"] == "real"
