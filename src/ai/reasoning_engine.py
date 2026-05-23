"""AI reasoning engine for signal correlation and decision making."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from enum import Enum

from ..utils.logger import get_logger

logger = get_logger(__name__)


class Confidence(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


@dataclass
class Reasoning:
    """A reasoning chain result."""
    conclusion: str
    confidence: Confidence
    evidence: list[str]
    score: float
    factors: dict[str, float]

    def to_dict(self) -> dict[str, Any]:
        return {
            "conclusion": self.conclusion,
            "confidence": self.confidence.value,
            "evidence": self.evidence,
            "score": self.score,
            "factors": self.factors,
        }


class ReasoningEngine:
    """Correlates signals and produces reasoned conclusions."""

    def __init__(self) -> None:
        self._factor_weights: dict[str, float] = {
            "sentiment": 0.25,
            "volume": 0.20,
            "kol_credibility": 0.20,
            "viral_velocity": 0.15,
            "narrative_alignment": 0.10,
            "community_health": 0.10,
        }
        self._reasoning_log: list[Reasoning] = []

    def reason(
        self,
        token: str,
        signals: dict[str, float],
        context: dict[str, Any] | None = None,
    ) -> Reasoning:
        """Produce a reasoned conclusion from multiple signals."""
        evidence: list[str] = []
        factors: dict[str, float] = {}
        weighted_sum = 0.0
        total_weight = 0.0

        for factor, weight in self._factor_weights.items():
            if factor in signals:
                value = max(0.0, min(1.0, signals[factor]))
                factors[factor] = round(value, 3)
                weighted_sum += value * weight
                total_weight += weight
                if value > 0.7:
                    evidence.append(f"Strong {factor} signal ({value:.2f})")
                elif value < 0.3:
                    evidence.append(f"Weak {factor} signal ({value:.2f})")

        score = weighted_sum / max(total_weight, 0.01)
        confidence = self._score_to_confidence(score)
        conclusion = self._generate_conclusion(token, score, factors)

        reasoning = Reasoning(
            conclusion=conclusion,
            confidence=confidence,
            evidence=evidence,
            score=round(score, 3),
            factors=factors,
        )
        self._reasoning_log.append(reasoning)
        logger.info("Reasoning: %s -> %s (score=%.3f)", token, conclusion, score)
        return reasoning

    def _score_to_confidence(self, score: float) -> Confidence:
        if score > 0.8:
            return Confidence.VERY_HIGH
        elif score > 0.6:
            return Confidence.HIGH
        elif score > 0.4:
            return Confidence.MEDIUM
        return Confidence.LOW

    def _generate_conclusion(self, token: str, score: float, factors: dict[str, float]) -> str:
        if score > 0.7:
            return f"{token} shows strong bullish signals across multiple dimensions"
        elif score > 0.5:
            return f"{token} shows moderate positive signals with mixed indicators"
        elif score > 0.3:
            return f"{token} shows weak signals, proceed with caution"
        return f"{token} shows bearish or neutral signals, low conviction"

    def get_history(self) -> list[Reasoning]:
        return list(self._reasoning_log)
