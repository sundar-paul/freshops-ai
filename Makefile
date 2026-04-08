.PHONY: help phase1 run-local run-api test deploy clean

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-25s\033[0m %s\n", $$1, $$2}'

setup-gcp: ## Enable GCP APIs and create service account
	python scripts/setup_gcp_apis.py

setup-bigquery: ## Create BigQuery datasets and tables
	python scripts/setup_bigquery.py

setup-storage: ## Create Cloud Storage buckets and upload docs
	python scripts/setup_cloud_storage.py

setup-search: ## Create Vertex AI Search datastores
	python scripts/setup_vertex_ai_search.py

seed-data: ## Generate and load synthetic data
	python scripts/generate_synthetic_data.py

phase1: setup-gcp setup-bigquery setup-storage seed-data setup-search ## Run all Phase 1 setup
	@echo "\n✅ Phase 1 Foundation complete!\n"

validate: ## Validate Phase 1 infrastructure
	python scripts/validate_phase1.py

run-local: ## Run agent locally with ADK dev UI
	adk web app/

run-api: ## Run agent as local API server
	adk api_server app/

test: ## Run all tests
	pytest tests/ -v

test-unit: ## Run unit tests only
	pytest tests/unit/ -v

test-eval: ## Run agent evaluation suite
	python tests/eval/run_eval.py

deploy: ## Deploy to Vertex AI Agent Engine
	python scripts/deploy_agent_engine.py

deploy-frontend: ## Deploy frontend to Cloud Run
	cd frontend && gcloud run deploy freshops-ui --source . --region europe-west2 --allow-unauthenticated

clean: ## Clean generated files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
