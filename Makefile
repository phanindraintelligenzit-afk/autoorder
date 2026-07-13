.PHONY: help install-backend install-frontend run-backend run-frontend run-all build lint clean

help:
	@echo "AutoOrder - AI Order Management Agent System"
	@echo ""
	@echo "Usage:"
	@echo "  make install-backend   Install Python dependencies"
	@echo "  make install-frontend  Install Node.js dependencies"
	@echo "  make run-backend       Start FastAPI backend (port 8000)"
	@echo "  make run-frontend      Start React dev server (port 5173)"
	@echo "  make run-all           Start everything with Docker Compose"
	@echo "  make build             Build all Docker images"
	@echo "  make lint              Run Python linting"

install-backend:
	cd backend && pip install -r requirements.txt

install-frontend:
	cd frontend && npm install

run-backend:
	cd backend && uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

run-frontend:
	cd frontend && npm run dev

run-all:
	docker compose up --build

build:
	docker compose build

lint:
	cd backend && pip install flake8 && flake8 . --max-line-length=100 --exclude=__pycache__