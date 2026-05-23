"""Alpha signal extraction and alert generation."""
from __future__ import annotations
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from ..utils.logger import get_logger

logger = get_logger(__name__)


class AlertLevel(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    ALPHA = "alpha"


@dataclass
class AlphaSignal:
    """An extracted alpha trading signal."""
    token: str
    level: AlertLevel
    title: str
    description: str
    confidence: float
    sources: list[str]
    metrics: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return {
            "token": self.token,
            "level": self.level.value,
            "title": self.title,
            "description": self.description,
            "confidence": self.confidence,
            "sources": self.sources,
            "metrics": self.metrics,
            "timestamp": self.timestamp,
        }


class AlphaExtractor:
    """Extracts alpha signals by correlating multiple data sources."""

    def __init__(self) -> None:
        self._signals: list[AlphaSignal] = []
        self._rules: list[dict[str, Any]] = []

    def add_rule(self, name: str, condition: dict[str, Any], level: AlertLevel) -> None:
        """Add an alpha detection rule."""
        self._rules.append({"name": name, "condition": condition, "level": level})
        logger.info("Added rule: %s", name)

    def evaluate(
        self,
        token: str,
        sentiment_score: float,
        viral_velocity: float,
        kol_mentions: int,
        community_growth: float,
        narrative_momentum: float,
    ) -> AlphaSignal | None:
        """Evaluate token signals against alpha rules."""
        metrics = {
            "sentiment": sentiment_score,
            "velocity": viral_velocity,
            "kol_mentions": kol_mentions,
            "community_growth": community_growth,
            "narrative": narrative_momentum,
        }

        if viral_velocity > 80 and sentiment_score > 0.5:
            signal = AlphaSignal(
                token=token,
                level=AlertLevel.ALPHA,
                title=f"🔥 {token} - Viral Breakout Detected",
                description=f"Explosive social velocity ({viral_velocity:.0f}/min) with strong positive sentiment",
                confidence=min(1.0, viral_velocity / 200),
                sources=["viral_detector", "sentiment_engine"],
                metrics=metrics,
            )
            self._signals.append(signal)
            return signal

        if kol_mentions >= 3 and community_growth > 2.0:
            signal = AlphaSignal(
                token=token,
                level=AlertLevel.WARNING,
                title=f"📢 {token} - KOL Accumulation Signal",
                description=f"{kol_mentions} credible KOLs discussing {token}",
                confidence=min(1.0, kol_mentions / 10),
                sources=["kol_tracker", "community_metrics"],
                metrics=metrics,
            )
            self._signals.append(signal)
            return signal

        if narrative_momentum > 60 and sentiment_score > 0.3:
            signal = AlphaSignal(
                token=token,
                level=AlertLevel.INFO,
                title=f"📊 {token} - Narrative Strength Building",
                description=f"High narrative momentum ({narrative_momentum:.0f}) with positive sentiment",
                confidence=0.6,
                sources=["narrative_tracker", "sentiment_engine"],
                metrics=metrics,
            )
            self._signals.append(signal)
            return signal

        return None

    def get_signals(self, level: AlertLevel | None = None, hours: float = 24) -> list[AlphaSignal]:
        """Get signals, optionally filtered by level and time."""
        cutoff = time.time() - (hours * 3600)
        filtered = [s for s in self._signals if s.timestamp > cutoff]
        if level:
            filtered = [s for s in filtered if s.level == level]
        return sorted(filtered, key=lambda s: s.confidence, reverse=True)
