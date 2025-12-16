# Contributing to JobOrchestrator

Thank you for your interest in contributing to JobOrchestrator!

## Development Setup

1. Clone the repository
2. Install in development mode:

   ```bash
   pip install -e ".[dev]"
   ```

3. Install git pre-commit hook:

   ```bash
   cp pre-commit-hook.sh .git/hooks/pre-commit
   chmod +x .git/hooks/pre-commit
   ```

   This will automatically run tests, formatting, linting, and type
   checking before each commit.

## Running Tests

```bash
python3 -m pytest tests/ -v
```

With coverage:

```bash
python3 -m pytest tests/ --cov=job_orchestrator --cov-report=html
```

## Code Quality

Before submitting a PR, ensure:

1. **Format code with Ruff:**

   ```bash
   python3 -m ruff format src tests
   ```

2. **Lint with Ruff:**

   ```bash
   python3 -m ruff check src tests
   ```

3. **Type check with mypy:**

   ```bash
   python3 -m mypy src
   ```

4. **All tests pass:**

   ```bash
   python3 -m pytest tests/
   ```

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests and linting
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## Code Style

- Follow PEP 8
- Use type hints for all functions
- Write docstrings for public APIs
- Keep functions focused and testable
- Aim for >90% test coverage
