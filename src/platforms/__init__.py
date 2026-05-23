"""Platform adapters for social media data collection."""
from .twitter import TwitterAdapter
from .telegram import TelegramAdapter
from .reddit import RedditAdapter
from .discord import DiscordAdapter
from .farcaster import FarcasterAdapter

__all__ = [
    "TwitterAdapter",
    "TelegramAdapter",
    "RedditAdapter",
    "DiscordAdapter",
    "FarcasterAdapter",
]
