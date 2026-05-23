"""Narrative and sector rotation tracker for crypto markets."""
from __future__ import annotations
import time
from dataclasses import dataclass
from typing import Any

from ..utils.logger import get_logger

logger = get_logger(__name__)

SECTOR_KEYWORDS: dict[str, list[str]] = {
    "AI": ["ai", "artificial intelligence", "machine learning", "neural", "gpt", "agent"],
    "DeFi": ["defi", "yield", "liquidity", "amm", "lending", "swap", "dex"],
    "L2": ["layer 2", "l2", "rollup", "optimism", "arbitrum", "zk"],
    "Memecoins": ["meme", "pepe", "doge", "shib", "wojak", "degen"],
    "RWA": ["rwa", "real world asset", "tokenize", "treasury", "bond"],
    "Gaming": ["gaming", "play to earn", "p2e", "metaverse", "nft game"],
    "DePIN": ["depin", "infrastructure", "sensor", "iot", "wireless"],
}


@dataclass
class NarrativeSignal:
    """Represents an emerging narrative."""
    sector: str
    momentum: float  # 0-100
    mention_count: int
    growth_rate: float  # % change
    top_tokens: list[str]
    timestamp: float


class NarrativeTracker:
    """Tracks and scores emerging crypto narratives."""

    def __init__(self) -> None:
        self._history: dict[str, list[tuple[float, int]]] = {s: [] for s in SECTOR_KEYWORDS}
        self._current_signals: dict[str, NarrativeSignal] = {}

    def ingest(self, texts: list[str], timestamp: float | None = None) -> None:
        """Ingest texts and classify by sector."""
        ts = timestamp or time.time()
        sector_counts: dict[str, int] = {s: 0 for s in SECTOR_KEYWORDS}

        for text in texts:
            lower = text.lower()
            for sector, keywords in SECTOR_KEYWORDS.items():
                if any(kw in lower for kw in keywords):
                    sector_counts[sector] += 1

        for sector, count in sector_counts.items():
            self._history[sector].append((ts, count))

    def get_narratives(self, min_momentum: float = 10.0) -> list[NarrativeSignal]:
        """Get current narrative signals above momentum threshold."""
        signals = []
        for sector, history in self._history.items():
            if len(history) < 2:
                continue
            recent = history[-10:]
            total = sum(c for _, c in recent)
            if total == 0:
                continue
            prev = history[-20:-10] if len(history) >= 20 else history[:max(1, len(history) // 2)]
            prev_total = sum(c for _, c in prev) or 1
            growth = ((total - prev_total) / prev_total) * 100
            momentum = min(100.0, total * (1 + growth / 100))

            if momentum >= min_momentum:
                signal = NarrativeSignal(
                    sector=sector,
                    momentum=round(momentum, 1),
                    mention_count=total,
                    growth_rate=round(growth, 1),
                    top_tokens=[],
                    timestamp=time.time(),
                )
                signals.append(signal)
                self._current_signals[sector] = signal

        signals.sort(key=lambda s: s.momentum, reverse=True)
        return signals

    def get_rotation_direction(self) -> dict[str, str]:
        """Determine if capital is rotating into or out of sectors."""
        result = {}
        for sector, signal in self._current_signals.items():
            if signal.growth_rate > 20:
                result[sector] = "rotating_in"
            elif signal.growth_rate < -20:
                result[sector] = "rotating_out"
            else:
                result[sector] = "stable"
        return result
