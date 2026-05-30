# Market Intelligence & Competitor Analytics Platform

A portfolio-grade market monitoring system for product prices, stock availability, competitor movement, anomalies, collection reliability, and Telegram alerts.

This is intentionally positioned as a **Market Intelligence & Competitor Analytics Platform**, not a price parser. The system models the complete data pipeline: external sources, collectors, raw snapshots, validation, normalized storage, analytics, REST API, dashboard, alerting, observability, tests, and CI.

## What The Platform Does

- Collects product snapshots from four source types: competitor website, marketplace API, mock partner API, and supplier CSV.
- Normalizes products into a unified structure: product name, category, price, currency, availability, source, and collection timestamp.
- Stores historical price and stock changes in PostgreSQL through SQLAlchemy models and Alembic migrations.
- Tracks collection reliability through `collection_runs`: status, start/end time, collected items, and error counts.
- Detects price drops, price increases, out-of-stock transitions, anomalous prices, underpriced products, overpriced products, and unstable categories.
- Exposes REST endpoints through FastAPI.
- Provides a Streamlit analytical dashboard.
- Sends Telegram alerts when `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are configured.
- Ships with Docker Compose, pytest tests, GitHub Actions CI, Prometheus metrics, and Grafana.

## Architecture

```text
Data Sources
   |
Collectors / Scrapers
   |
Raw Product Snapshots
   |
Validation & Cleaning
   |
PostgreSQL
   |
Analytics Layer
   |
FastAPI + Dashboard + Telegram Alerts
```

## Business Insight Examples

The dashboard and `/analytics/summary` endpoint are designed to produce business-facing conclusions, for example:

- Marketplace B is on average cheaper than the market median for comparable products.
- Category "accessories" has the highest price volatility in the demo dataset.
- Products with sharp weekend drops are surfaced in the Top-10 Price Drops view.
- Underpriced products are detected by comparing latest prices to category medians.
- Out-of-stock risk is visible by source, making supplier reliability easier to compare.
- Collection reliability is measured by source through successful runs, failed runs, and error counts.

## Data Model

Core tables:

- `sources`: source name, type, base URL, active flag.
- `products`: source product identity, normalized name, category, brand, URL, creation time.
- `price_history`: price, currency, availability, collection time.
- `price_alerts`: alert type, old/new values, percentage change, creation time.
- `collection_runs`: source, started/finished timestamps, status, collected items, errors.

## Analytics

The dashboard includes:

- Average price by category.
- Competitor price index.
- Top-10 price drops.
- Top-10 price growth.
- Anomalous prices.
- Out-of-stock share.
- Collected products by day.
- Collection errors by source.
- Unstable categories.

## REST API

Important endpoints:

- `GET /health`
- `GET /sources`
- `POST /sources`
- `GET /products`
- `GET /products/{product_id}/history`
- `POST /collections/run`
- `GET /alerts`
- `GET /analytics/category-average`
- `GET /analytics/competitor-index`
- `GET /analytics/top-price-drops`
- `GET /analytics/top-price-growth`
- `GET /analytics/anomalies`
- `GET /analytics/out-of-stock-share`
- `GET /analytics/items-by-day`
- `GET /analytics/collection-errors`
- `GET /analytics/unstable-categories`
- `GET /analytics/summary`
- `GET /metrics`

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

Services:

- API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

Seed local demo data:

```bash
python scripts/seed_demo.py
```

Run a collection manually:

```bash
curl -X POST http://localhost:8000/collections/run \
  -H "Content-Type: application/json" \
  -d '{"source_id": null}'
```

## Local Development

```bash
python -m pip install -e .
python scripts/seed_demo.py
uvicorn app.main:app --reload
streamlit run dashboard/streamlit_app.py
```

Run tests:

```bash
pytest --cov=app --cov-report=term-missing
```

Run migrations:

```bash
alembic upgrade head
```

## Telegram Alerts

Set these variables in `.env` or Docker Compose:

```bash
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

Alerts are emitted for:

- `PRICE_DROP`
- `PRICE_INCREASE`
- `OUT_OF_STOCK`

## Repository Structure

```text
app/
  api/           FastAPI routes
  collectors/    CSV, mock API, marketplace, competitor website collectors
  core/          Settings
  db/            SQLAlchemy models, session, seed sources
  services/      Collection pipeline, analytics, scheduler, Telegram alerts
dashboard/       Streamlit dashboard
alembic/         Database migrations
data/            Demo supplier CSV
scripts/         Demo seed script
tests/           Unit and API tests
```

## Why This Is More Than Scraping

The project includes operational concepts that matter in real market intelligence systems: collection run status, failure accounting, historical price storage, anomaly detection, source comparison, alert delivery, metrics, and CI-backed tests. That makes it suitable as a flagship portfolio case for backend/data engineering roles.
