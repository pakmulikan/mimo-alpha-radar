"""Farcaster protocol adapter for crypto social intelligence."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

from ..utils.rate_limiter import RateLimiter
from ..utils.logger import get_logger

logger = get_logger(__name__)

NEYNAR_API = "https://api.neynar.com/v2"


@dataclass
class FarcasterCast:
    """Represents a Farcaster cast (post)."""
    hash: str
    author_fid: int
    author_username: str
    text: str
    timestamp: str
    reactions: int
    recasts: int
    replies: int
    channel: str | None


class FarcasterAdapter:
    """Farcaster data collection adapter using Neynar API."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key
        self.rate_limiter = RateLimiter(max_calls=100, period=60)

    async def search_casts(self, query: str, limit: int = 50) -> list[FarcasterCast]:
        """Search Farcaster casts by keyword."""
        await self.rate_limiter.acquire()
        logger.info("Searching Farcaster for '%s'", query)
        return []

    async def get_channel_casts(self, channel_id: str, limit: int = 50) -> list[FarcasterCast]:
        """Get recent casts from a Farcaster channel."""
        await self.rate_limiter.acquire()
        logger.debug("Fetching casts from channel %s", channel_id)
        return []

    async def get_trending_topics(self) -> list[dict[str, Any]]:
        """Get trending topics on Farcaster."""
        await self.rate_limiter.acquire()
        return []

    async def get_user_casts(self, fid: int, limit: int = 25) -> list[FarcasterCast]:
        """Get recent casts from a user."""
        await self.rate_limiter.acquire()
        return []
