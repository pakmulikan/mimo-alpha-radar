"""Multi-platform content scraper with rate limiting and caching."""
from __future__ import annotations
import asyncio
import time
from dataclasses import dataclass, field
from typing import Any, Callable

from ..utils.rate_limiter import RateLimiter
from ..utils.cache import LRUCache
from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ScrapedContent:
    """Container for scraped social media content."""
    platform: str
    author: str
    text: str
    timestamp: float
    metrics: dict[str, int] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def engagement_score(self) -> float:
        """Calculate normalized engagement score."""
        likes = self.metrics.get("likes", 0)
        replies = self.metrics.get("replies", 0)
        shares = self.metrics.get("shares", 0)
        return likes * 1.0 + replies * 2.0 + shares * 3.0


class MultiPlatformScraper:
    """Orchestrates scraping across multiple social platforms."""

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self.rate_limiter = RateLimiter(max_calls=60, period=60)
        self.cache = LRUCache(max_size=5000, ttl=300)
        self._platforms: dict[str, Callable] = {}
        self._running = False

    def register_platform(self, name: str, scraper_fn: Callable) -> None:
        """Register a platform scraper function."""
        self._platforms[name] = scraper_fn
        logger.info("Registered platform: %s", name)

    async def scrape_keyword(self, keyword: str, limit: int = 100) -> list[ScrapedContent]:
        """Scrape keyword across all registered platforms."""
        cache_key = f"scrape:{keyword}:{limit}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            logger.debug("Cache hit for %s", cache_key)
            return cached

        tasks = []
        for name, scraper in self._platforms.items():
            tasks.append(self._scrape_platform(name, scraper, keyword, limit))

        results = await asyncio.gather(*tasks, return_exceptions=True)
        all_content: list[ScrapedContent] = []

        for result in results:
            if isinstance(result, Exception):
                logger.error("Scrape error: %s", result)
                continue
            all_content.extend(result)

        all_content.sort(key=lambda c: c.timestamp, reverse=True)
        self.cache.set(cache_key, all_content)
        return all_content

    async def _scrape_platform(
        self, name: str, scraper: Callable, keyword: str, limit: int
    ) -> list[ScrapedContent]:
        """Scrape a single platform with rate limiting."""
        await self.rate_limiter.acquire()
        try:
            logger.debug("Scraping %s for '%s'", name, keyword)
            return await scraper(keyword, limit)
        except Exception as exc:
            logger.error("Platform %s failed: %s", name, exc)
            return []
