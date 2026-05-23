"""Token bucket rate limiter for API call management."""
from __future__ import annotations
import asyncio
import time
from collections import deque

from .logger import get_logger

logger = get_logger(__name__)


class RateLimiter:
    """Async rate limiter using sliding window approach."""

    def __init__(self, max_calls: int, period: float) -> None:
        self.max_calls = max_calls
        self.period = period
        self._timestamps: deque[float] = deque()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Acquire a rate limit slot, waiting if necessary."""
        async with self._lock:
            now = time.time()
            self._prune(now)

            if len(self._timestamps) >= self.max_calls:
                oldest = self._timestamps[0]
                wait_time = self.period - (now - oldest)
                if wait_time > 0:
                    logger.debug("Rate limited, waiting %.2fs", wait_time)
                    await asyncio.sleep(wait_time)

            self._timestamps.append(time.time())

    def _prune(self, now: float) -> None:
        """Remove expired timestamps."""
        cutoff = now - self.period
        while self._timestamps and self._timestamps[0] < cutoff:
            self._timestamps.popleft()

    @property
    def remaining(self) -> int:
        """Get remaining calls in current window."""
        now = time.time()
        self._prune(now)
        return max(0, self.max_calls - len(self._timestamps))

    def reset(self) -> None:
        """Reset the rate limiter."""
        self._timestamps.clear()
