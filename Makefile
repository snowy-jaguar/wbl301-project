.PHONY: help dev sync format lint test coverage run serve clean

help:  ## List available commands
	@grep -E '^[a-z]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

dev:  ## Install runtime, dev and test dependencies and git hooks
	uv sync --all-groups
	uv run pre-commit install

sync:  ## Install runtime dependencies only
	uv sync --no-dev

format:  ## Format code with ruff
	uv run ruff format .
	uv run ruff check --fix .

lint:  ## Lint without changing files
	uv run ruff format --check .
	uv run ruff check .

test:  ## Run the test suite
	uv run pytest

run:  ## Start the dev server with auto-reload
	uv run uvicorn --factory app.main:create_app --reload

serve:  ## Start the server without reload
	uv run uvicorn --factory app.main:create_app --host 0.0.0.0 --port 8000

clean:  ## Remove caches
	rm -rf .pytest_cache .ruff_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
