"""Viral content detection engine for early signal identification."""
from __future__ import annotations
import time
from dataclasses import dataclass
from typing import Any

from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ViralSignal:
    """Represents a detected viral signal."""
    token: str
    platform: str
    velocity: float  # mentions per minute
    peak_velocity: float
    acceleration: float
    confidence: float
    timestamp: float
    sample_posts: list[str]

    @property
    def is_explosive(self) -> bool:
        return self.velocity > 100 and self.acceleration > 5


class ViralDetector:
    """Detects viral content and rapid engagement spikes."""

    def __init__(self, velocity_threshold: float = 50.0, window_seconds: int = 300) -> None:
        self.velocity_threshold = velocity_threshold
        self.window_seconds = window_seconds
        self._mention_buffer: dict[str, list[float]] = {}
        self._signals: list[ViralSignal] = []

    def record_mention(self, token: str, platform: str, timestamp: float | None = None) -> None:
        """Record a token mention for velocity tracking."""
        ts = timestamp or time.time()
        key = f"{token}:{platform}"
        if key not in self._mention_buffer:
            self._mention_buffer[key] = []
        self._mention_buffer[key].append(ts)
        self._prune_old(key, ts)

    def check_velocity(self, token: str, platform: str) -> ViralSignal | None:
        """Check if a token is going viral on a platform."""
        key = f"{token}:{platform}"
        now = time.time()
        self._prune_old(key, now)
        mentions = self._mention_buffer.get(key, [])
        if len(mentions) < 5:
            return None

        velocity = len(mentions) / (self.window_seconds / 60)
        if velocity < self.velocity_threshold:
            return None

        accel = self._compute_acceleration(key)
        confidence = min(1.0, velocity / (self.velocity_threshold * 3))

        signal = ViralSignal(
            token=token,
            platform=platform,
            velocity=round(velocity, 2),
            peak_velocity=round(velocity * 1.1, 2),
            acceleration=round(accel, 2),
            confidence=round(confidence, 3),
            timestamp=now,
            sample_posts=[],
        )
        self._signals.append(signal)
        logger.warning("VIRAL DETECTED: %s on %s (v=%.1f/min)", token, platform, velocity)
        return signal

    def get_recent_signals(self, hours: float = 1.0) -> list[ViralSignal]:
        """Get viral signals from the last N hours."""
        cutoff = time.time() - (hours * 3600)
        return [s for s in self._signals if s.timestamp > cutoff]

    def _prune_old(self, key: str, now: float) -> None:
        cutoff = now - self.window_seconds
        if key in self._mention_buffer:
            self._mention_buffer[key] = [t for t in self._mention_buffer[key] if t > cutoff]

    def _compute_acceleration(self, key: str) -> float:
        mentions = self._mention_buffer.get(key, [])
        if len(mentions) < 10:
            return 0.0
        mid = len(mentions) // 2
        first_half = len([t for t in mentions[:mid]])
        second_half = len([t for t in mentions[mid:]])
        return (second_half - first_half) / max(first_half, 1) * 10
