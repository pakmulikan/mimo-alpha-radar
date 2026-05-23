"""Discord server monitoring adapter for crypto communities."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

from ..utils.rate_limiter import RateLimiter
from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class DiscordMessage:
    """Represents a Discord message."""
    message_id: int
    channel_id: int
    channel_name: str
    guild_name: str
    author: str
    content: str
    timestamp: str
    reactions: dict[str, int]
    mentions: list[str]


class DiscordAdapter:
    """Discord data collection adapter."""

    def __init__(self, bot_token: str) -> None:
        self.bot_token = bot_token
        self.rate_limiter = RateLimiter(max_calls=50, period=60)
        self._channels: dict[int, dict[str, Any]] = {}

    def add_channel(self, channel_id: int, name: str, guild: str) -> None:
        """Add a channel to monitor."""
        self._channels[channel_id] = {"name": name, "guild": guild}
        logger.info("Monitoring Discord channel: #%s in %s", name, guild)

    async def get_messages(self, channel_id: int, limit: int = 100) -> list[DiscordMessage]:
        """Get recent messages from a channel."""
        await self.rate_limiter.acquire()
        logger.debug("Fetching %d messages from channel %d", limit, channel_id)
        return []

    async def search_channel(self, channel_id: int, keyword: str) -> list[DiscordMessage]:
        """Search messages in a channel."""
        await self.rate_limiter.acquire()
        logger.info("Searching channel %d for '%s'", channel_id, keyword)
        return []

    async def get_server_activity(self, guild_id: int) -> dict[str, Any]:
        """Get server activity metrics."""
        return {
            "guild_id": guild_id,
            "total_messages_24h": 0,
            "active_users": 0,
            "most_active_channels": [],
        }
