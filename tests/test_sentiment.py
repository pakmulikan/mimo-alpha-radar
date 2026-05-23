"""Tests for the sentiment engine."""
import pytest
from radar.sentiment_engine import SentimentEngine, SentimentLabel


@pytest.fixture
def engine() -> SentimentEngine:
    return SentimentEngine()


class TestSentimentEngine:
    def test_analyze_bullish(self, engine: SentimentEngine) -> None:
        texts = ["BTC is going to the moon!", "Very bullish on this pump"]
        result = engine.analyze(texts, source="twitter")
        assert result.score > 0
        assert result.label in (SentimentLabel.BULLISH, SentimentLabel.VERY_BULLISH)
        assert result.volume == 2

    def test_analyze_bearish(self, engine: SentimentEngine) -> None:
        texts = ["This is a scam rug pull", "Dump incoming sell now"]
        result = engine.analyze(texts, source="twitter")
        assert result.score < 0

    def test_analyze_neutral(self, engine: SentimentEngine) -> None:
        texts = ["Hello world", "Nice weather today"]
        result = engine.analyze(texts)
        assert result.score == 0.0

    def test_trend_detection(self, engine: SentimentEngine) -> None:
        engine.analyze(["bearish sell crash"])
        engine.analyze(["bullish moon buy pump"])
        trend = engine.get_trend()
        assert trend in ("improving", "stable", "insufficient_data")

    def test_keywords_extracted(self, engine: SentimentEngine) -> None:
        texts = ["bitcoin bitcoin bitcoin ethereum"]
        result = engine.analyze(texts)
        assert "bitcoin" in result.keywords

    def test_actionable_threshold(self, engine: SentimentEngine) -> None:
        texts = ["moon"] * 100
        result = engine.analyze(texts)
        assert isinstance(result.is_actionable, bool)
