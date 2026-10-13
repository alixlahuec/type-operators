# Code quality
checks:
	uv run ruff check .
fixes:
	uv run ruff format .
typecheck:
	uv run mypy .

# Development
docs\:cli:
	uv run typer type_operators.cli utils docs --name type_operators --output type_operators/cli/README.md
test:
	uv run pytest -vvv --snapshot-update
test\:coverage:
	uv run pytest -vvv --cov=type_operators --cov-report=term-missing
