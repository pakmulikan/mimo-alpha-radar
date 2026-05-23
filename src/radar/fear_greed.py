"""Crypto Fear & Greed Index calculator from social signals."""
from __future__ import annotations
import time
from dataclasses import dataclass
from typing import Any

from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class FearGreedReading:
    """A single Fear & Greed Index reading."""
    value: int  # 0-100
    label: str
    social_volume: float
    sentiment_score: float
    volatility: float
    dominance_shift: float
    timestamp: float


LABELS = {
    (0, 25): "Extreme Fear",
    (25, 45): "Fear",
    (45, 55): "Neutral",
    (55, 75): "Greed",
    (75, 101): "Extreme Greed",
}


class FearGreedIndex:
    """Calculates Fear & Greed Index from multiple social signals."""

    def __init__(self) -> None:
        self._readings: list[FearGreedReading] = []
        self._weights = {
            "sentiment": 0.30,
            "volume": 0.25,
            "volatility": 0.20,
            "dominance": 0.15,
            "engagement": 0.10,
        }

    def calculate(
        self,
        sentiment_score: float,
        volume_normalized: float,
        volatility: float,
        dominance_shift: float,
        engagement_normalized: float = 0.5,
    ) -> FearGreedReading:
        """Calculate Fear & Greed Index from component signals."""
        components = {
            "sentiment": self._normalize_sentiment(sentiment_score),
            "volume": min(1.0, volume_normalized) * 100,
            "volatility": (1.0 - min(1.0, volatility)) * 100,
            "dominance": self._normalize_dominance(dominance_shift),
            "engagement": min(1.0, engagement_normalized) * 100,
        }

        value = sum(
            components[k] * self._weights[k] for k in components
        )
        value = max(0, min(100, int(value)))

        label = "Neutral"
        for (lo, hi), lbl in LABELS.items():
            if lo <= value < hi:
                label = lbl
                break

        reading = FearGreedReading(
            value=value,
            label=label,
            social_volume=volume_normalized,
            sentiment_score=sentiment_score,
            volatility=volatility,
            dominance_shift=dominance_shift,
            timestamp=time.time(),
        )
        self._readings.append(reading)
        logger.info("Fear & Greed: %d (%s)", value, label)
        return reading

    def get_history(self, hours: int = 24) -> list[FearGreedReading]:
        """Get readings from the last N hours."""
        cutoff = time.time() - (hours * 3600)
        return [r for r in self._readings if r.timestamp > cutoff]

    def get_trend(self) -> str:
        """Get overall trend direction."""
        if len(self._readings) < 2:
            return "insufficient_data"
        recent = self._readings[-1].value
        prev = self._readings[-2].value
        diff = recent - prev
        if diff > 5:
            return "increasing_greed"
        elif diff < -5:
            return "increasing_fear"
        return "stable"

    def _normalize_sentiment(self, score: float) -> float:
        """Convert -1..1 sentiment to 0..100 scale."""
        return (score + 1) * 50

    def _normalize_dominance(self, shift: float) -> float:
        """Normalize BTC dominance shift."""
        return max(0, min(100, 50 + shift * 100))
