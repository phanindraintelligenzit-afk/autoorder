.PHONY: help install-backend install-frontend run-backend run-frontend dev docker-build docker-up lint test clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install-backend: ## Install backend dependencies
	cd backend && pip install -r requirements.txt

install-frontend: ## Install frontend dependencies
	cd frontend && npm ci

run-backend: ## Run the backend server
	cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000

run-frontend: ## Run the frontend dev server
	cd frontend && npm run dev

dev: ## Run both backend and frontend in dev mode
	@echo "Run backend and frontend in separate terminals:"
	@echo "  make run-backend"
	@echo "  make run-frontend"

docker-build: ## Build all Docker images
	docker compose build

docker-up: ## Start all services with Docker Compose
	docker compose up -d

docker-down: ## Stop all services
	docker compose down

lint: ## Run linters
	cd backend && python -m flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	cd frontend && npm run build

test: ## Run tests (placeholder)
	@echo "Tests not yet implemented"

clean: ## Clean up artifacts
	rm -rf frontend/dist
	rm -rf __pycache__ .pytest_cache
	find . -name "*.pyc" -delete