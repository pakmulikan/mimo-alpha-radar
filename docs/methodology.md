# MiMo Alpha Radar — Methodology

## Overview

MiMo Alpha Radar is a **Crypto Social Intelligence Engine** that aggregates, processes, and analyzes social media signals to extract actionable alpha for cryptocurrency markets.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Data Sources                       │
│  Twitter · Telegram · Reddit · Discord · Farcaster  │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│              Ingestion Layer (scraper.py)            │
│     Rate Limiting · Caching · Deduplication         │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│              Processing Pipeline                     │
│  NLP Pipeline · Bot Detection · Entity Extraction   │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│               Analysis Engines                       │
│ Sentiment · Viral Detection · KOL Tracking          │
│ Narrative Tracker · Fear & Greed · Community Metrics│
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│            Signal Correlation Layer                   │
│       AI Reasoning Engine · Alpha Extractor          │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                 Output Layer                         │
│      Alerts · Dashboard · API · WebSocket            │
└─────────────────────────────────────────────────────┘
```

## Component Methodology

### 1. Sentiment Analysis (sentiment_engine.py)

Multi-model approach combining:
- **FinBERT-Crypto** fine-tuned transformer for crypto-specific sentiment
- **Lexicon-based** scoring with crypto-native terminology
- **Weighted aggregation** across platforms (Twitter 35%, Telegram 25%, Reddit 20%, Discord 10%, Farcaster 10%)
- **Confidence calibration** based on sample variance and volume

Output: Sentiment score [-1.0, 1.0] with confidence metric

### 2. KOL Tracking (kol_tracker.py)

Credibility scoring formula:
```
credibility = accuracy×0.4 + engagement×0.3 + volume×0.15 + reach×0.15
```

- Tracks historical call accuracy (win/loss)
- Tier system: S (>0.85), A (>0.70), B (>0.50), C (≤0.50)
- Minimum follower threshold enforcement
- Real-time credibility updates on call resolution

### 3. Viral Detection (viral_detector.py)

Velocity-based detection:
- Sliding window mention counting (default: 5 minutes)
- Acceleration measurement (second derivative)
- Cross-platform velocity aggregation
- Confidence scoring based on velocity vs. threshold ratio

Signal: velocity > threshold AND acceleration > 0

### 4. Bot Detection (bot_detector.py)

Multi-signal bot classification:
- Account age (< 30 days → +0.25)
- Posting frequency (> 10/hr → +0.20)
- Content duplication ratio (> 40% → +0.25)
- Follower/following ratio anomalies
- Whitelist support for verified accounts

Threshold: probability > 0.75 → classified as bot

### 5. Narrative Tracking (narrative_tracker.py)

Sector classification with keyword matching across 7 sectors:
- AI, DeFi, L2, Memecoins, RWA, Gaming, DePIN

Momentum calculation:
```
momentum = total_mentions × (1 + growth_rate/100)
```

Rotation detection: > 20% growth = rotating in, < -20% = rotating out

### 6. Fear & Greed Index (fear_greed.py)

Composite index (0-100) from weighted signals:
- Sentiment (30%): normalized to 0-100 scale
- Volume (25%): social volume normalized
- Volatility (20%): inverse of market stability
- Dominance (15%): BTC dominance shift
- Engagement (10%): community engagement rate

Labels: Extreme Fear (0-25), Fear (25-45), Neutral (45-55), Greed (55-75), Extreme Greed (75-100)

### 7. Alpha Extraction (alpha_extractor.py)

Rule-based signal correlation combining:
- Viral velocity + sentiment → Breakout alerts
- KOL convergence + community growth → Accumulation signals
- Narrative momentum + sentiment → Narrative strength signals

## Data Integrity

- **Bot filtering**: All social data filtered through bot detector before analysis
- **Rate limiting**: Sliding window rate limiter per platform
- **Caching**: LRU cache with TTL for deduplication and performance
- **Provenance**: All signals tagged with source platform and timestamp

## Limitations

- Sentiment analysis is probabilistic, not deterministic
- Viral detection depends on sampling rate
- KOL credibility requires historical track record
- Narrative classification uses keyword matching (not semantic)
- All signals should be combined with fundamental analysis
