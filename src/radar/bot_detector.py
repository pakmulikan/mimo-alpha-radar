"""Bot and astroturfing detection for authentic signal filtering."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class BotScore:
    """Bot probability assessment for an account."""
    account: str
    platform: str
    bot_probability: float
    signals: list[str]
    account_age_days: int
    post_frequency: float  # posts per hour
    duplicate_ratio: float

    @property
    def is_bot(self) -> bool:
        return self.bot_probability > 0.75


class BotDetector:
    """Identifies bot accounts and coordinated inauthentic behavior."""

    def __init__(self, threshold: float = 0.75) -> None:
        self.threshold = threshold
        self._known_bots: set[str] = set()
        self._whitelist: set[str] = set()

    def analyze_account(
        self,
        account: str,
        platform: str,
        account_age_days: int,
        post_frequency: float,
        duplicate_ratio: float,
        follower_following_ratio: float,
        **kwargs: Any,
    ) -> BotScore:
        """Analyze an account for bot-like behavior."""
        signals: list[str] = []
        score = 0.0

        if account_age_days < 30:
            score += 0.25
            signals.append("new_account")

        if post_frequency > 10:
            score += 0.20
            signals.append("high_frequency_posting")

        if duplicate_ratio > 0.4:
            score += 0.25
            signals.append("high_duplicate_content")

        if follower_following_ratio < 0.01:
            score += 0.15
            signals.append("low_ff_ratio")

        if follower_following_ratio > 100:
            score += 0.10
            signals.append("suspicious_ff_ratio")

        bot_score = BotScore(
            account=account,
            platform=platform,
            bot_probability=min(1.0, score),
            signals=signals,
            account_age_days=account_age_days,
            post_frequency=post_frequency,
            duplicate_ratio=duplicate_ratio,
        )

        if bot_score.is_bot:
            self._known_bots.add(f"{platform}:{account}")
            logger.warning("Bot detected: %s on %s (%.1f%%)", account, platform, score * 100)

        return bot_score

    def filter_authentic(self, accounts: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Filter out suspected bot accounts."""
        return [
            a for a in accounts
            if f"{a.get('platform', '')}:{a.get('account', '')}" not in self._known_bots
        ]

    def add_to_whitelist(self, account: str, platform: str) -> None:
        """Whitelist a verified account."""
        key = f"{platform}:{account}"
        self._whitelist.add(key)
        self._known_bots.discard(key)

    @property
    def known_bot_count(self) -> int:
        return len(self._known_bots)
