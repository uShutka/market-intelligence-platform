# Market Intelligence & Competitor Analytics Platform

![GitHub banner](docs/assets/github-banner.png)

## Project Overview

This is a production-style Python platform for market monitoring, competitor analytics, price history tracking, anomaly detection, dashboarding, and automated alerts.

The project demonstrates how raw data from messy external sources can be collected, validated, stored, analyzed, exposed through APIs, and turned into business-facing insights.

## Business Problem

Retail and e-commerce teams often track competitor prices, stock status, marketplace movement, and supplier files manually. That creates slow reporting, stale spreadsheets, missed price changes, and poor visibility into competitor behavior.

The platform solves this by creating an automated market intelligence workflow:

- Collect product data from multiple source types.
- Store historical price and availability changes.
- Detect price drops, price increases, out-of-stock events, market outliers, and unstable categories.
- Provide REST API access for internal tools.
- Show analytical dashboards for business users.
- Send Telegram alerts when important market events happen.

## Solution

The system automates the full workflow:

1. Collects product snapshots from competitor websites, marketplace APIs, mock partner APIs, and supplier CSV files.
2. Stores raw incoming payloads in a raw data layer.
3. Validates and normalizes records.
4. Upserts product records and appends price history.
5. Tracks pipeline reliability with `collection_runs`.
6. Calculates analytics and business insights.
7. Exposes metrics through FastAPI endpoints and a Streamlit dashboard.
8. Sends Telegram alerts for important price and stock events.

## Architecture

![Architecture](docs/diagrams/architecture.png)

```text
Data Sources
-> Collectors / Scrapers
-> Raw Data Layer
-> Validation & Cleaning
-> PostgreSQL
-> Analytics Layer
-> FastAPI + Dashboard + Telegram Alerts
```

## Features

- Multi-source collection: competitor website, marketplace, mock API, supplier CSV.
- Playwright-based website collector with demo fallback data.
- Raw product snapshot storage before transformation.
- Pydantic validation and duplicate detection.
- Product normalization and historical price tracking.
- Price drop and price increase alerts.
- Out-of-stock transition alerts.
- Underpriced and overpriced product detection versus market median.
- Category volatility and anomaly detection.
- Collection run monitoring with status, collected item count, and error count.
- FastAPI REST API with Swagger docs.
- Streamlit analytical dashboard.
- Telegram Bot API integration.
- APScheduler-based recurring collection jobs.
- Docker Compose setup with PostgreSQL, Redis, API, dashboard, Prometheus, and Grafana.
- Alembic migration.
- pytest test suite and GitHub Actions CI.

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- pandas
- Playwright
- APScheduler
- Streamlit
- Plotly
- Telegram Bot API
- Prometheus / Grafana
- Docker / Docker Compose
- pytest
- GitHub Actions

## Database Schema

![Database schema](docs/diagrams/database_schema.png)

Main entities:

- `sources`: configured data sources and source type.
- `raw_product_snapshots`: raw payloads, validation status, and validation errors.
- `products`: normalized product identity and metadata.
- `price_history`: historical price and stock availability snapshots.
- `price_alerts`: detected price and availability events.
- `collection_runs`: operational reliability data for each collection run.

## Data Pipeline

```text
Collector
  -> ProductSnapshot
  -> raw_product_snapshots
  -> validation
  -> products
  -> price_history
  -> alert rules
  -> analytics
  -> API / dashboard / Telegram
```

Pipeline reliability is tracked through `collection_runs`:

- `started_at`
- `finished_at`
- `status`
- `items_collected`
- `errors_count`
- `error_message`

## API Endpoints

Core endpoints:

- `GET /health`
- `GET /sources`
- `POST /sources`
- `GET /products`
- `GET /products/{product_id}/history`
- `GET /raw-snapshots`
- `GET /collections/runs`
- `POST /collections/run`
- `GET /alerts`

Analytics endpoints:

- `GET /analytics/summary`
- `GET /analytics/category-average`
- `GET /analytics/competitor-index`
- `GET /analytics/top-price-drops`
- `GET /analytics/top-price-growth`
- `GET /analytics/anomalies`
- `GET /analytics/underpriced`
- `GET /analytics/overpriced`
- `GET /analytics/out-of-stock-share`
- `GET /analytics/items-by-day`
- `GET /analytics/collection-errors`
- `GET /analytics/unstable-categories`
- `GET /metrics`

![Swagger API](docs/screenshots/api-swagger.png)

## Dashboard Screenshots

Dashboard overview:

![Dashboard overview](docs/screenshots/dashboard-overview.png)

Price history chart:

![Price history chart](docs/screenshots/price-history-chart.png)

Top price drops table:

![Top price drops](docs/screenshots/top-price-drops-table.png)

Telegram alert example:

![Telegram alert example](docs/screenshots/telegram-alert-example.png)

## Analytics Results

The demo dataset produces business-facing insights such as:

- Marketplace B is on average 6.2% cheaper than the market median.
- 4 products show a recent price drop, led by CarryPro Laptop Sleeve at 23.7%.
- Category "accessories" has the highest price volatility at 8.9% average absolute change.
- 2 products were detected as underpriced compared to category median.
- 1 product is priced at least 10% above comparable market median.
- Supplier CSV has the highest out-of-stock share at 33.3%.

Dashboard metrics include:

- Average price by category.
- Competitor price index.
- Top-10 price drops.
- Top-10 price growth.
- Anomalous prices.
- Underpriced and overpriced products.
- Out-of-stock share.
- Collected products by day.
- Errors by source.
- Unstable categories.

## How To Run

Clone the repository and create an environment file:

```bash
cp .env.example .env
```

Start the full stack:

```bash
docker compose up --build
```

Open:

- API docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

Seed local demo data:

```bash
python scripts/seed_demo.py
```

Run one collection manually:

```bash
curl -X POST http://localhost:8000/collections/run \
  -H "Content-Type: application/json" \
  -d '{"source_id": null}'
```

## Tests

```bash
pytest --cov=market_intelligence --cov-report=term-missing
```

The test suite covers:

- API health and source endpoints.
- CSV collection.
- Raw snapshot storage.
- Price history creation.
- Price drop and out-of-stock alert rules.
- Competitor index and price movement analytics.
- Underpriced and overpriced product detection.
- Snapshot validation and duplicate detection.

## Engineering Notes

This project is intentionally built as a maintainable system, not a one-file scraper.

Engineering choices:

- `src/` package layout.
- Separate collectors, repositories, services, analytics, validation, database, and alerting modules.
- Environment-based configuration through Pydantic settings.
- Alembic migration for schema management.
- Raw data layer for auditability.
- Collection run tracking for pipeline reliability.
- Dockerized local stack.
- CI through GitHub Actions.
- Prometheus metrics exposed from FastAPI.

## Repository Structure

```text
src/market_intelligence/
  api/
  collectors/
  services/
  repositories/
  analytics/
  database/
  alerts/
  validation/
dashboard/
data/
docs/
alembic/
scripts/
tests/
```

## Known Limitations

- Demo sources are used for portfolio purposes.
- Real competitor websites may require source-specific selectors and anti-bot handling.
- Anomaly detection is threshold/statistics based, not machine-learning based.
- Telegram alerts require valid bot credentials.
- Historical analysis improves as more collection runs accumulate.

## Future Improvements

- Add role-based authentication.
- Add Celery workers for high-volume scraping.
- Add dbt-style analytical marts.
- Add source-specific retry and backoff policies.
- Add export to Excel and PDF reports.
- Add advanced anomaly detection.
- Add Grafana dashboard provisioning.
