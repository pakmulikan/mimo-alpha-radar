"""Key Opinion Leader (KOL) tracking and credibility scoring."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any

from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class KOLProfile:
    """Profile of a tracked KOL."""
    handle: str
    platform: str
    followers: int
    credibility_score: float
    accuracy_rate: float
    total_calls: int
    successful_calls: int
    avg_engagement: float
    topics: list[str] = field(default_factory=list)
    recent_sentiment: str = "neutral"

    @property
    def tier(self) -> str:
        if self.credibility_score > 0.85:
            return "S"
        elif self.credibility_score > 0.70:
            return "A"
        elif self.credibility_score > 0.50:
            return "B"
        return "C"


class KOLTracker:
    """Tracks and scores crypto KOLs across platforms."""

    def __init__(self, min_followers: int = 5000) -> None:
        self.min_followers = min_followers
        self._profiles: dict[str, KOLProfile] = {}
        self._call_history: dict[str, list[dict[str, Any]]] = {}

    def register_kol(self, handle: str, platform: str, followers: int, **kwargs: Any) -> KOLProfile:
        """Register a new KOL for tracking."""
        profile = KOLProfile(
            handle=handle,
            platform=platform,
            followers=followers,
            credibility_score=kwargs.get("credibility", 0.5),
            accuracy_rate=kwargs.get("accuracy", 0.5),
            total_calls=0,
            successful_calls=0,
            avg_engagement=kwargs.get("avg_engagement", 0.0),
            topics=kwargs.get("topics", []),
        )
        key = f"{platform}:{handle}"
        self._profiles[key] = profile
        self._call_history[key] = []
        logger.info("Registered KOL: %s on %s (followers: %d)", handle, platform, followers)
        return profile

    def record_call(self, handle: str, platform: str, token: str, direction: str, timestamp: float) -> None:
        """Record a KOL's trading call for accuracy tracking."""
        key = f"{platform}:{handle}"
        if key not in self._profiles:
            logger.warning("Unknown KOL: %s", key)
            return
        self._call_history[key].append({
            "token": token,
            "direction": direction,
            "timestamp": timestamp,
            "outcome": None,
        })
        self._profiles[key].total_calls += 1

    def resolve_call(self, handle: str, platform: str, token: str, profitable: bool) -> None:
        """Resolve a KOL's call with outcome."""
        key = f"{platform}:{handle}"
        if key not in self._call_history:
            return
        for call in reversed(self._call_history[key]):
            if call["token"] == token and call["outcome"] is None:
                call["outcome"] = "win" if profitable else "loss"
                profile = self._profiles[key]
                if profitable:
                    profile.successful_calls += 1
                profile.accuracy_rate = profile.successful_calls / max(profile.total_calls, 1)
                profile.credibility_score = self._compute_credibility(profile)
                break

    def get_top_kols(self, n: int = 10) -> list[KOLProfile]:
        """Get top KOLs by credibility score."""
        sorted_kols = sorted(
            self._profiles.values(),
            key=lambda k: k.credibility_score,
            reverse=True,
        )
        return sorted_kols[:n]

    def _compute_credibility(self, profile: KOLProfile) -> float:
        """Compute composite credibility score."""
        acc = profile.accuracy_rate * 0.4
        eng = min(1.0, profile.avg_engagement / 10000) * 0.3
        vol = min(1.0, profile.total_calls / 50) * 0.15
        fol = min(1.0, profile.followers / 100000) * 0.15
        return round(acc + eng + vol + fol, 3)
