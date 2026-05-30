.PHONY: install test run-api run-dashboard seed docker-up docker-down

install:
	python -m pip install -e .

test:
	pytest --cov=market_intelligence --cov-report=term-missing

run-api:
	uvicorn market_intelligence.api.main:app --reload

run-dashboard:
	streamlit run dashboard/streamlit_app.py

seed:
	python scripts/seed_demo.py

docker-up:
	docker compose up --build

docker-down:
	docker compose down
