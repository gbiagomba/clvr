.PHONY: help install install-dev test test-verbose test-coverage lint format clean docker-build docker-run validate build run release

# Default target
.DEFAULT_GOAL := help

# Variables
PYTHON := python3
PIP := $(PYTHON) -m pip
VENV := venv
CLI := cli/clvr.py
VERSION := 1.0.0

# Colors for output
GREEN := \033[0;32m
YELLOW := \033[1;33m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(GREEN)clvr - Command Line Vulnerability Reporter$(NC)"
	@echo "Version: $(VERSION)"
	@echo ""
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

install: ## Install dependencies and set up the project
	@echo "$(GREEN)Installing clvr...$(NC)"
	@chmod +x install.sh
	@./install.sh

install-dev: ## Install development dependencies
	@echo "$(GREEN)Installing development dependencies...$(NC)"
	$(PIP) install -r requirements.txt
	$(PIP) install pytest pytest-cov black flake8 mypy
	chmod +x $(CLI)

build: ## Make CLI executable
	@echo "$(GREEN)Building clvr...$(NC)"
	chmod +x $(CLI)

run: build ## Run clvr interactively
	@echo "$(GREEN)Running clvr...$(NC)"
	./$(CLI) new

test: ## Run tests
	@echo "$(GREEN)Running tests...$(NC)"
	$(PYTHON) -m pytest tests/ -v

test-verbose: ## Run tests with verbose output
	@echo "$(GREEN)Running tests (verbose)...$(NC)"
	$(PYTHON) -m pytest tests/ -vv

test-coverage: ## Run tests with coverage report
	@echo "$(GREEN)Running tests with coverage...$(NC)"
	$(PYTHON) -m pytest tests/ --cov=cli --cov-report=html --cov-report=term

lint: ## Run linting checks
	@echo "$(GREEN)Running linting checks...$(NC)"
	$(PYTHON) -m flake8 cli/ --max-line-length=120 --ignore=E501,W503
	$(PYTHON) -m mypy cli/ --ignore-missing-imports

format: ## Format code with black
	@echo "$(GREEN)Formatting code...$(NC)"
	$(PYTHON) -m black cli/ tests/

validate: ## Validate all JSON files in examples/
	@echo "$(GREEN)Validating JSON files...$(NC)"
	@for file in examples/*.json; do \
		if [ -f "$$file" ]; then \
			echo "Validating $$file..."; \
			./$(CLI) validate "$$file" || exit 1; \
		fi \
	done
	@echo "$(GREEN)All validations passed!$(NC)"

docker-build: ## Build Docker image
	@echo "$(GREEN)Building Docker image...$(NC)"
	docker build -t clvr:$(VERSION) .
	docker tag clvr:$(VERSION) clvr:latest

docker-build-multi: ## Build multi-architecture Docker image
	@echo "$(GREEN)Building multi-architecture Docker image...$(NC)"
	docker buildx build --platform linux/amd64,linux/arm64 -t clvr:$(VERSION) .

docker-run: ## Run clvr in Docker
	@echo "$(GREEN)Running clvr in Docker...$(NC)"
	docker run -it -v $$(pwd):/home/clvr clvr:latest

docker-shell: ## Open shell in Docker container
	@echo "$(GREEN)Opening shell in Docker container...$(NC)"
	docker run -it -v $$(pwd):/home/clvr --entrypoint /bin/bash clvr:latest

clean: ## Clean generated files and caches
	@echo "$(YELLOW)Cleaning generated files...$(NC)"
	rm -rf __pycache__
	rm -rf cli/__pycache__
	rm -rf cli/providers/__pycache__
	rm -rf tests/__pycache__
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info
	rm -f examples/*.json examples/*.md
	rm -f *.log
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "$(GREEN)Clean complete!$(NC)"

clean-all: clean ## Clean everything including venv
	@echo "$(YELLOW)Cleaning virtual environment...$(NC)"
	rm -rf $(VENV)
	@echo "$(GREEN)Deep clean complete!$(NC)"

venv: ## Create virtual environment
	@echo "$(GREEN)Creating virtual environment...$(NC)"
	$(PYTHON) -m venv $(VENV)
	@echo "$(GREEN)Virtual environment created. Activate with: source $(VENV)/bin/activate$(NC)"

deps: ## Install/update dependencies
	@echo "$(GREEN)Installing/updating dependencies...$(NC)"
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

release: test ## Create a release (requires clean git state)
	@echo "$(GREEN)Creating release v$(VERSION)...$(NC)"
	@if [ -n "$$(git status --porcelain)" ]; then \
		echo "$(YELLOW)Warning: Git working directory is not clean$(NC)"; \
		exit 1; \
	fi
	git tag -a v$(VERSION) -m "Release version $(VERSION)"
	@echo "$(GREEN)Release tag v$(VERSION) created. Push with: git push origin v$(VERSION)$(NC)"

version: ## Show version
	@echo "clvr version $(VERSION)"
