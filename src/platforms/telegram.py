"""Telegram group/channel monitoring adapter."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

from ..utils.rate_limiter import RateLimiter
from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class TelegramMessage:
    """Represents a Telegram message."""
    message_id: int
    chat_id: int
    chat_title: str
    author: str
    text: str
    timestamp: int
    views: int
    forwards: int
    replies: int


class TelegramAdapter:
    """Telegram data collection adapter for crypto groups."""

    def __init__(self, api_id: str, api_hash: str, bot_token: str | None = None) -> None:
        self.api_id = api_id
        self.api_hash = api_hash
        self.bot_token = bot_token
        self.rate_limiter = RateLimiter(max_calls=30, period=60)
        self._monitored_groups: dict[int, str] = {}

    def add_group(self, chat_id: int, name: str) -> None:
        """Add a group to monitor."""
        self._monitored_groups[chat_id] = name
        logger.info("Monitoring Telegram group: %s (%d)", name, chat_id)

    async def get_messages(self, chat_id: int, limit: int = 100) -> list[TelegramMessage]:
        """Get recent messages from a monitored group."""
        await self.rate_limiter.acquire()
        logger.debug("Fetching %d messages from chat %d", limit, chat_id)
        return []

    async def search_group(self, chat_id: int, keyword: str) -> list[TelegramMessage]:
        """Search for keyword in a group's messages."""
        await self.rate_limiter.acquire()
        logger.info("Searching '%s' in chat %d", keyword, chat_id)
        return []

    async def get_group_stats(self, chat_id: int) -> dict[str, Any]:
        """Get group statistics."""
        return {
            "chat_id": chat_id,
            "name": self._monitored_groups.get(chat_id, "unknown"),
            "member_count": 0,
            "messages_24h": 0,
            "active_members": 0,
        }
