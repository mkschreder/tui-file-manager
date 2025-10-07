# File Manager Makefile
# This Makefile provides common development tasks for the file-manager project

.PHONY: help lint test clean install install-dev format check-format run

# Default target - show help
.DEFAULT_GOAL := help

# Colors for help output
BLUE := \033[36m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
NC := \033[0m # No Color

##@ General

help: ## Display this help message
	@echo "$(BLUE)File Manager Development Commands$(NC)"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"; printf "Usage:\n  make $(GREEN)<target>$(NC)\n"} /^[a-zA-Z_0-9-]+:.*?##/ { printf "  $(GREEN)%-15s$(NC) %s\n", $$1, $$2 } /^##@/ { printf "\n$(BLUE)%s$(NC)\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Development

install: ## Install the package in production mode
	pip install .

install-dev: ## Install the package in development mode with all dependencies
	pip install -e ".[dev]"

##@ Code Quality

lint: ## Run pre-commit hooks on all files
	pre-commit run --all-files

format: ## Format code with black and ruff
	python -m black src/ tests/
	python -m ruff check --fix src/ tests/

check-format: ## Check code formatting without making changes
	python -m black --check src/ tests/
	python -m ruff check src/ tests/

##@ Testing

test: ## Run all pytest tests
	python -m pytest

test-verbose: ## Run all pytest tests with verbose output
	python -m pytest -v

test-coverage: ## Run tests with coverage report
	python -m pytest --cov=file_manager --cov-report=html --cov-report=term-missing

##@ Utilities

clean: ## Clean up build artifacts and cache files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/
	rm -rf dist/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .pytest_cache/

run: ## Run the file manager application
	python -m file_manager.main

##@ Documentation

docs: ## Build the static documentation site
	mkdocs build -d site

serve: ## Serve the documentation site locally for live preview
	mkdocs serve -a 0.0.0.0:8000

##@ Release

build: ## Build the package
	python -m build

check-build: ## Check the built package
	twine check dist/*
