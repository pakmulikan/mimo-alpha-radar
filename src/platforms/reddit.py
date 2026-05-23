"""Reddit crypto subreddit monitoring adapter."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

from ..utils.rate_limiter import RateLimiter
from ..utils.logger import get_logger

logger = get_logger(__name__)

DEFAULT_SUBREDDITS = [
    "CryptoCurrency", "CryptoMarkets", "Bitcoin", "ethereum",
    "Solana", "defi", "CryptoMoonShots", "altcoin",
]


@dataclass
class RedditPost:
    """Represents a Reddit post."""
    id: str
    subreddit: str
    title: str
    selftext: str
    author: str
    score: int
    upvote_ratio: float
    num_comments: int
    created_utc: float
    url: str


class RedditAdapter:
    """Reddit data collection adapter for crypto subreddits."""

    def __init__(self, client_id: str, client_secret: str, user_agent: str) -> None:
        self.client_id = client_id
        self.client_secret = client_secret
        self.user_agent = user_agent
        self.rate_limiter = RateLimiter(max_calls=60, period=60)
        self._subreddits: list[str] = list(DEFAULT_SUBREDDITS)

    def set_subreddits(self, subreddits: list[str]) -> None:
        """Override default subreddit list."""
        self._subreddits = subreddits
        logger.info("Set subreddits: %s", ", ".join(subreddits))

    async def get_hot_posts(self, subreddit: str, limit: int = 50) -> list[RedditPost]:
        """Get hot posts from a subreddit."""
        await self.rate_limiter.acquire()
        logger.debug("Fetching hot posts from r/%s", subreddit)
        return []

    async def search_posts(self, query: str, subreddit: str | None = None, limit: int = 50) -> list[RedditPost]:
        """Search posts across subreddits."""
        await self.rate_limiter.acquire()
        target = subreddit or "all"
        logger.info("Searching r/%s for '%s'", target, query)
        return []

    async def scan_all_subreddits(self, keyword: str, limit: int = 25) -> list[RedditPost]:
        """Scan all monitored subreddits for a keyword."""
        results: list[RedditPost] = []
        for sub in self._subreddits:
            posts = await self.search_posts(keyword, sub, limit)
            results.extend(posts)
        logger.info("Scanned %d subreddits, found %d posts for '%s'", len(self._subreddits), len(results), keyword)
        return results
