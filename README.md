# MiMo Alpha Radar 🛰️

**Crypto Social Intelligence Engine** — Real-time sentiment analysis, KOL tracking, viral detection, and alpha signal extraction across Twitter, Telegram, Reddit, Discord, and Farcaster.

Built for the **Xiaomi MiMo 100T Token Creator Incentive Program**.

---

## Features

- **Multi-Platform Scraping** — Aggregates social data from Twitter/X, Telegram, Reddit, Discord, and Farcaster
- **Sentiment Engine** — FinBERT-based crypto sentiment analysis with cross-platform weighted scoring
- **KOL Tracker** — Tracks Key Opinion Leaders with credibility scoring and call accuracy tracking
- **Viral Detector** — Real-time velocity-based viral content detection with acceleration metrics
- **Bot Detector** — Multi-signal bot and astroturfing detection to filter inauthentic activity
- **Narrative Tracker** — Sector rotation detection across AI, DeFi, L2, Memecoins, RWA, Gaming, DePIN
- **Fear & Greed Index** — Composite social fear/greed index from 5 weighted signals
- **Community Metrics** — Community health scoring with growth and engagement tracking
- **Alpha Extractor** — Correlates all signals to generate actionable alpha alerts
- **AI Reasoning Engine** — Multi-factor correlation with confidence scoring

## Architecture

```
Data Sources → Ingestion → NLP Pipeline → Analysis Engines → Signal Correlation → Alerts
```

See [docs/methodology.md](docs/methodology.md) for detailed methodology documentation.

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/pakmulikan/mimo-alpha-radar.git
cd mimo-alpha-radar

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e .

# Copy environment config
cp .env.example .env
# Edit .env with your API keys
```

### Docker

```bash
docker-compose up -d
```

### Usage

```python
from radar import SentimentEngine, KOLTracker, ViralDetector, AlphaExtractor

# Initialize engines
sentiment = SentimentEngine()
viral = ViralDetector()
kol = KOLTracker()
alpha = AlphaExtractor()

# Analyze sentiment
result = sentiment.analyze(["BTC is pumping!", "Very bullish"], source="twitter")
print(f"Sentiment: {result.label.value} ({result.score:.2f})")

# Check for viral signals
viral.record_mention("PEPE", "twitter")
signal = viral.check_velocity("PEPE", "twitter")

# Evaluate alpha signal
signal = alpha.evaluate(
    token="BTC",
    sentiment_score=0.7,
    viral_velocity=95.0,
    kol_mentions=5,
    community_growth=3.2,
    narrative_momentum=72.0,
)
```

### Running Tests

```bash
make test
```

### API Server

```bash
make serve
# API available at http://localhost:8000
```

## Project Structure

```
mimo-alpha-radar/
├── src/
│   ├── radar/           # Core engine modules
│   │   ├── sentiment_engine.py
│   │   ├── kol_tracker.py
│   │   ├── viral_detector.py
│   │   ├── bot_detector.py
│   │   ├── narrative_tracker.py
│   │   ├── fear_greed.py
│   │   ├── community_metrics.py
│   │   └── alpha_extractor.py
│   ├── platforms/       # Platform adapters
│   │   ├── twitter.py
│   │   ├── telegram.py
│   │   ├── reddit.py
│   │   ├── discord.py
│   │   └── farcaster.py
│   ├── ai/              # AI/ML pipeline
│   │   ├── nlp_pipeline.py
│   │   └── reasoning_engine.py
│   └── utils/           # Utilities
│       ├── rate_limiter.py
│       ├── config.py
│       ├── logger.py
│       └── cache.py
├── tests/
├── docs/
├── examples/
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

## Configuration

All configuration via environment variables or `.env` file. See [`.env.example`](.env.example) for all options.

## Documentation

- [Methodology](docs/methodology.md) — Detailed analysis methodology
- [Sample Alerts](examples/sample_alerts.yaml) — Alert configuration examples

## Tech Stack

- **Python 3.11+** — Core language
- **FastAPI** — REST API server
- **Transformers (FinBERT)** — NLP/sentiment model
- **Redis** — Caching and pub/sub
- **Docker** — Containerization
- **pytest** — Testing framework

## License

MIT License

---

*Built with MiMo 🧠 — Xiaomi's AI Reasoning Model*
