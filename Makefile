.PHONY: help install test test-watch coverage lint format typecheck quality clean pre-commit

# Default target
help:
	@echo "JobOrchestrator - Development Commands"
	@echo "================================"
	@echo ""
	@echo "Setup:"
	@echo "  make install        Install package and dev dependencies"
	@echo "  make install-hooks  Install git pre-commit hook"
	@echo ""
	@echo "Testing (TDD):"
	@echo "  make test          Run all tests"
	@echo "  make test-watch    Run tests in watch mode (continuous)"
	@echo "  make coverage      Run tests with coverage report"
	@echo ""
	@echo "Code Quality:"
	@echo "  make format        Format code with ruff"
	@echo "  make lint          Run ruff linter"
	@echo "  make typecheck     Run mypy type checker"
	@echo "  make quality       Run all quality checks (format + lint + type)"
	@echo ""
	@echo "Pre-commit:"
	@echo "  make pre-commit    Run all pre-commit checks (required before commit)"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean         Remove cache and build files"

# Setup
install:
	python3 -m pip install -e ".[dev]"
	@echo "✅ Package installed in development mode"

install-hooks:
	cp pre-commit-hook.sh .git/hooks/pre-commit
	chmod +x .git/hooks/pre-commit
	@echo "✅ Git pre-commit hook installed"
	@echo "   All commits will now be validated automatically"

# Testing (TDD)
test:
	@echo "🧪 Running tests..."
	python3 -m pytest tests/ -v

test-watch:
	@echo "🔄 Running tests in watch mode (press Ctrl+C to stop)..."
	@echo "   Tests will re-run automatically when files change"
	@touch /tmp/.test-watch-marker
	@while true; do \
		python3 -m pytest tests/ -v; \
		echo ""; \
		echo "⏳ Waiting for file changes... (Ctrl+C to stop)"; \
		if command -v fswatch >/dev/null 2>&1; then \
			fswatch -1 src/ tests/; \
		elif command -v inotifywait >/dev/null 2>&1; then \
			inotifywait -r -e modify src/ tests/; \
		else \
			while ! find src/ tests/ -type f -newer /tmp/.test-watch-marker 2>/dev/null | grep -q .; do \
				sleep 1; \
			done; \
			touch /tmp/.test-watch-marker; \
		fi; \
	done

coverage:
	@echo "📊 Running tests with coverage..."
	python3 -m pytest tests/ --cov=src --cov-report=term-missing --cov-report=html
	@echo ""
	@echo "✅ Coverage report generated: htmlcov/index.html"

# Code Quality
format:
	@echo "🎨 Formatting code with ruff..."
	python3 -m ruff format src tests demo.py
	@echo "✅ Code formatted"

lint:
	@echo "🔍 Running linter (ruff)..."
	python3 -m ruff check src tests
	@echo "✅ No linting errors"

typecheck:
	@echo "🔤 Type checking with mypy..."
	python3 -m mypy src
	@echo "✅ No type errors"

quality: format lint typecheck
	@echo ""
	@echo "✅ All code quality checks passed!"

# Pre-commit checks (required before committing)
pre-commit:
	@echo "🔍 Running pre-commit checks..."
	@echo ""
	./pre-commit-hook.sh

# Cleanup
clean:
	@echo "🧹 Cleaning up..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .coverage htmlcov .mypy_cache
	@echo "✅ Cleanup complete"

# TDD Workflow helpers
red:
	@echo "🔴 RED phase: Write a failing test"
	@echo "   1. Create/edit test in tests/"
	@echo "   2. Run: make test"
	@echo "   3. Verify it FAILS"

green:
	@echo "🟢 GREEN phase: Make the test pass"
	@echo "   1. Write minimal code to pass the test"
	@echo "   2. Run: make test"
	@echo "   3. Verify it PASSES"

refactor:
	@echo "🔵 REFACTOR phase: Clean up the code"
	@echo "   1. Improve code quality"
	@echo "   2. Run: make quality"
	@echo "   3. Run: make test"
	@echo "   4. Verify everything still works"

commit:
	@echo "💾 Ready to commit?"
	@echo "   1. Run: make pre-commit"
	@echo "   2. If passed: git add . && git commit -m 'type: description'"
	@echo "   3. Push: git push"

# Quick development loop
dev-loop:
	@echo "🔄 Development Loop (TDD)"
	@echo "========================"
	@echo "1. Write test (RED)   → make test"
	@echo "2. Write code (GREEN) → make test"
	@echo "3. Refactor (BLUE)    → make quality && make test"
	@echo "4. Commit             → make pre-commit && git commit"
	@echo ""
	@echo "Remember: Small commits, test first, never commit broken code!"
