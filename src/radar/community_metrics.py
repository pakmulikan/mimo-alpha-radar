"""Community health and growth metrics tracker."""
from __future__ import annotations
import time
from dataclasses import dataclass
from typing import Any

from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class CommunityReport:
    """Community health report for a token/project."""
    token: str
    total_members: int
    active_members: int
    engagement_rate: float
    growth_rate: float  # daily %
    sentiment_distribution: dict[str, float]
    top_contributors: list[str]
    health_score: float  # 0-100
    timestamp: float

    @property
    def is_growing(self) -> bool:
        return self.growth_rate > 0.5

    @property
    def health_grade(self) -> str:
        if self.health_score > 80:
            return "A"
        elif self.health_score > 60:
            return "B"
        elif self.health_score > 40:
            return "C"
        return "D"


class CommunityMetrics:
    """Tracks and analyzes community health metrics."""

    def __init__(self) -> None:
        self._reports: dict[str, list[CommunityReport]] = {}
        self._snapshots: dict[str, dict[str, Any]] = {}

    def snapshot(
        self,
        token: str,
        total_members: int,
        active_members: int,
        messages_24h: int,
        new_members_24h: int,
        sentiment: dict[str, float] | None = None,
    ) -> CommunityReport:
        """Take a community health snapshot."""
        engagement_rate = active_members / max(total_members, 1)
        growth_rate = (new_members_24h / max(total_members - new_members_24h, 1)) * 100

        health = self._compute_health(
            engagement_rate, growth_rate, messages_24h, total_members
        )

        report = CommunityReport(
            token=token,
            total_members=total_members,
            active_members=active_members,
            engagement_rate=round(engagement_rate, 4),
            growth_rate=round(growth_rate, 2),
            sentiment_distribution=sentiment or {},
            top_contributors=[],
            health_score=round(health, 1),
            timestamp=time.time(),
        )

        if token not in self._reports:
            self._reports[token] = []
        self._reports[token].append(report)
        logger.info("Community snapshot: %s health=%.1f grade=%s", token, health, report.health_grade)
        return report

    def compare(self, token: str, days: int = 7) -> dict[str, float]:
        """Compare current metrics to N days ago."""
        reports = self._reports.get(token, [])
        if len(reports) < 2:
            return {}
        current = reports[-1]
        cutoff = time.time() - (days * 86400)
        old = next((r for r in reports if r.timestamp > cutoff), reports[0])
        return {
            "member_growth": current.total_members - old.total_members,
            "engagement_change": current.engagement_rate - old.engagement_rate,
            "health_change": current.health_score - old.health_score,
        }

    def _compute_health(
        self, engagement: float, growth: float, messages: int, members: int
    ) -> float:
        """Compute composite health score."""
        eng_score = min(100, engagement * 200)
        growth_score = min(100, max(0, 50 + growth * 10))
        activity_score = min(100, (messages / max(members, 1)) * 100)
        return eng_score * 0.4 + growth_score * 0.3 + activity_score * 0.3
