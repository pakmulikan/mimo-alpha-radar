"""NLP pipeline for crypto text processing and classification."""
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Any

from ..utils.logger import get_logger

logger = get_logger(__name__)

CRYPTO_PATTERN = re.compile(
    r'\b(BTC|ETH|SOL|AVAX|MATIC|DOT|ADA|LINK|DOGE|SHIB|PEPE|WIF|BONK|JUP|RENDER|FET|TAO)\b',
    re.IGNORECASE
)
URL_PATTERN = re.compile(r'https?://\S+')
MENTION_PATTERN = re.compile(r'@\w+')


@dataclass
class ProcessedText:
    """Result of NLP pipeline processing."""
    original: str
    cleaned: str
    tokens: list[str]
    entities: list[str]
    hashtags: list[str]
    urls: list[str]
    is_crypto_related: bool
    language: str


class NLPPipeline:
    """Text preprocessing and entity extraction pipeline."""

    def __init__(self, languages: list[str] | None = None) -> None:
        self.supported_languages = languages or ["en"]
        self._custom_entities: dict[str, list[str]] = {}
        self._stopwords = {"the", "a", "an", "is", "are", "was", "were", "in", "on", "at", "to", "for", "of"}

    def process(self, text: str) -> ProcessedText:
        """Run full NLP pipeline on input text."""
        cleaned = self._clean(text)
        tokens = self._tokenize(cleaned)
        entities = self._extract_entities(text)
        hashtags = self._extract_hashtags(text)
        urls = URL_PATTERN.findall(text)

        return ProcessedText(
            original=text,
            cleaned=cleaned,
            tokens=tokens,
            entities=entities,
            hashtags=hashtags,
            urls=urls,
            is_crypto_related=len(entities) > 0,
            language=self._detect_language(text),
        )

    def batch_process(self, texts: list[str]) -> list[ProcessedText]:
        """Process a batch of texts."""
        return [self.process(text) for text in texts]

    def add_custom_entities(self, category: str, entities: list[str]) -> None:
        """Add custom entity list for recognition."""
        self._custom_entities[category] = [e.lower() for e in entities]
        logger.info("Added %d custom entities for category '%s'", len(entities), category)

    def _clean(self, text: str) -> str:
        """Clean text by removing URLs, mentions, and normalizing."""
        text = URL_PATTERN.sub('', text)
        text = MENTION_PATTERN.sub('', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _tokenize(self, text: str) -> list[str]:
        """Simple whitespace tokenization with stopword removal."""
        tokens = text.lower().split()
        return [t for t in tokens if t not in self._stopwords and len(t) > 1]

    def _extract_entities(self, text: str) -> list[str]:
        """Extract crypto token entities from text."""
        matches = CRYPTO_PATTERN.findall(text)
        entities = list(set(m.upper() for m in matches))

        lower_text = text.lower()
        for category, items in self._custom_entities.items():
            for item in items:
                if item in lower_text:
                    entities.append(f"{category}:{item}")

        return entities

    def _extract_hashtags(self, text: str) -> list[str]:
        """Extract hashtags from text."""
        return re.findall(r'#(\w+)', text)

    def _detect_language(self, text: str) -> str:
        """Simple language detection placeholder."""
        return "en"
