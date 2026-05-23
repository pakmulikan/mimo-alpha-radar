"""Application configuration management."""
from __future__ import annotations
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class PlatformConfig:
    """Platform-specific configuration."""
    twitter_bearer_token: str = ""
    telegram_api_id: str = ""
    telegram_api_hash: str = ""
    telegram_bot_token: str = ""
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "MiMoAlphaRadar/1.0"
    discord_bot_token: str = ""
    farcaster_api_key: str = ""


@dataclass
class EngineConfig:
    """Engine behavior configuration."""
    sentiment_model: str = "finbert-crypto"
    viral_velocity_threshold: float = 50.0
    bot_detection_threshold: float = 0.75
    min_kol_followers: int = 5000
    scan_interval_seconds: int = 60
    cache_ttl_seconds: int = 300
    max_concurrent_scrapes: int = 10
    alert_cooldown_seconds: int = 300


@dataclass
class Config:
    """Main application configuration."""
    platforms: PlatformConfig = field(default_factory=PlatformConfig)
    engine: EngineConfig = field(default_factory=EngineConfig)
    log_level: str = "INFO"
    data_dir: str = "./data"

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        return cls(
            platforms=PlatformConfig(
                twitter_bearer_token=os.getenv("TWITTER_BEARER_TOKEN", ""),
                telegram_api_id=os.getenv("TELEGRAM_API_ID", ""),
                telegram_api_hash=os.getenv("TELEGRAM_API_HASH", ""),
                reddit_client_id=os.getenv("REDDIT_CLIENT_ID", ""),
                reddit_client_secret=os.getenv("REDDIT_CLIENT_SECRET", ""),
                discord_bot_token=os.getenv("DISCORD_BOT_TOKEN", ""),
                farcaster_api_key=os.getenv("FARCASTER_API_KEY", ""),
            ),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )

    @classmethod
    def from_yaml(cls, path: str | Path) -> "Config":
        """Load configuration from YAML file."""
        with open(path) as f:
            data = yaml.safe_load(f) or {}
        config = cls.from_env()
        if "log_level" in data:
            config.log_level = data["log_level"]
        return config
