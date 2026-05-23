"""Real-time sentiment analysis engine for crypto social content."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Any

from ..utils.logger import get_logger

logger = get_logger(__name__)


class SentimentLabel(Enum):
    VERY_BULLISH = "very_bullish"
    BULLISH = "bullish"
    NEUTRAL = "neutral"
    BEARISH = "bearish"
    VERY_BEARISH = "very_bearish"


@dataclass
class SentimentResult:
    """Result of sentiment analysis."""
    label: SentimentLabel
    confidence: float
    score: float  # -1.0 to 1.0
    volume: int
    keywords: list[str]
    source_breakdown: dict[str, float]

    @property
    def is_actionable(self) -> bool:
        return self.confidence > 0.75 and abs(self.score) > 0.5


class SentimentEngine:
    """Aggregates sentiment signals from multiple sources."""

    def __init__(self, model_name: str = "finbert-crypto") -> None:
        self.model_name = model_name
        self._weights: dict[str, float] = {
            "twitter": 0.35,
            "telegram": 0.25,
            "reddit": 0.20,
            "discord": 0.10,
            "farcaster": 0.10,
        }
        self._history: list[SentimentResult] = []

    def analyze(self, texts: list[str], source: str = "mixed") -> SentimentResult:
        """Analyze sentiment of a batch of texts."""
        scores = [self._score_text(text) for text in texts]
        avg_score = sum(scores) / max(len(scores), 1)
        confidence = min(1.0, len(scores) / 50.0) * self._calibrate_confidence(scores)
        keywords = self._extract_keywords(texts)

        label = self._score_to_label(avg_score)
        result = SentimentResult(
            label=label,
            confidence=round(confidence, 3),
            score=round(avg_score, 4),
            volume=len(texts),
            keywords=keywords,
            source_breakdown={source: avg_score},
        )
        self._history.append(result)
        return result

    def get_trend(self, window: int = 10) -> str:
        """Determine sentiment trend over recent window."""
        if len(self._history) < 2:
            return "insufficient_data"
        recent = self._history[-window:]
        scores = [r.score for r in recent]
        delta = scores[-1] - scores[0]
        if delta > 0.15:
            return "improving"
        elif delta < -0.15:
            return "deteriorating"
        return "stable"

    def _score_text(self, text: str) -> float:
        """Score a single text (-1.0 to 1.0). Placeholder for ML model."""
        bullish_words = {"moon", "bullish", "pump", "buy", "long", "accumulate", "breakout"}
        bearish_words = {"dump", "bearish", "sell", "short", "crash", "rug", "scam"}
        words = set(text.lower().split())
        b = len(words & bullish_words)
        s = len(words & bearish_words)
        total = b + s
        if total == 0:
            return 0.0
        return (b - s) / total

    def _score_to_label(self, score: float) -> SentimentLabel:
        if score > 0.5:
            return SentimentLabel.VERY_BULLISH
        elif score > 0.15:
            return SentimentLabel.BULLISH
        elif score > -0.15:
            return SentimentLabel.NEUTRAL
        elif score > -0.5:
            return SentimentLabel.BEARISH
        return SentimentLabel.VERY_BEARISH

    def _calibrate_confidence(self, scores: list[float]) -> float:
        if len(scores) < 2:
            return 0.5
        variance = sum((s - sum(scores) / len(scores)) ** 2 for s in scores) / len(scores)
        return max(0.3, 1.0 - variance)

    def _extract_keywords(self, texts: list[str]) -> list[str]:
        word_freq: dict[str, int] = {}
        for text in texts:
            for word in text.lower().split():
                if len(word) > 3:
                    word_freq[word] = word_freq.get(word, 0) + 1
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [w for w, _ in sorted_words[:10]]
