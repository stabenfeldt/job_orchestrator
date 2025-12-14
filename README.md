# JobOrchestrator

[![CI](https://github.com/stabenfeldt/job_orchestrator/actions/workflows/ci.yml/badge.svg)](https://github.com/stabenfeldt/job_orchestrator/actions/workflows/ci.yml)
[![Dependabot Status](https://img.shields.io/badge/Dependabot-enabled-success.svg)](https://github.com/stabenfeldt/job_orchestrator/network/updates)

A Python library for dependency-aware job orchestration using topological sorting.

## Features

- Parse job definitions from YAML files with optional shell commands
- Automatic dependency resolution with topological sorting
- **Execute jobs as shell commands** in dependency order
- Detect circular dependencies
- Validate missing dependencies
- CLI support
- Type-safe implementation with full type hints
- Comprehensive test coverage

## Getting Started

1. **Clone the repository:**

   ```bash
   git clone https://github.com/stabenfeldt/job_orchestrator.git
   cd job_orchestrator
   ```

2. **Install the package:**

   For system-wide installation (recommended):
   ```bash
   sudo python3 -m pip install -e .
   ```

   Or for user installation:
   ```bash
   python3 -m pip install --user -e .
   ```

3. **Try the example:**

   ```bash
   job-orchestrator examples/jobs.yaml --execute -v
   ```

   If `job-orchestrator` is not found, use:
   ```bash
   python3 -m job_orchestrator.cli examples/jobs.yaml --execute -v
   ```

## Installation

**Requirements:** Python 3.9 or higher

For system-wide installation:
```bash
sudo python3 -m pip install -e .
```

For user installation:
```bash
python3 -m pip install --user -e .
```

For development:

```bash
sudo python3 -m pip install -e ".[dev]"
```

Or:

```bash
python3 -m pip install --user -e ".[dev]"
```

## Usage

```bash
# Show execution order
job-orchestrator examples/jobs.yaml

# Execute jobs
job-orchestrator examples/jobs.yaml --execute

# Execute with verbose output
job-orchestrator examples/jobs.yaml --execute -v

# Continue on failure
job-orchestrator examples/jobs.yaml --execute --continue-on-failure
```

If `job-orchestrator` is not in your PATH, use the module syntax:

```bash
python3 -m job_orchestrator.cli examples/jobs.yaml
```

## YAML Format

```yaml
compress_files:
  run: |
    echo "Compressing files for backup..."

encrypt_files:
  run: |
    echo "Encrypting files for secure backup..."

create_secure_backup:
  dependencies:
    - compress_files
    - encrypt_files
  run: |
    echo "Creating secure backup from compressed and encrypted files..."

upload_to_cloud:
  dependencies:
    - create_secure_backup
  run: |
    echo "Uploading secure backup to cloud storage..."
```

The `run:` field is optional. Jobs without it will be included in dependency resolution but not execute any commands.

## Development

### Running Tests

```bash
# Run all tests
python3 -m pytest

# Run with coverage
python3 -m pytest --cov=job_orchestrator --cov-report=html

# Run specific test file
python3 -m pytest tests/test_queue.py -v

# Run with verbose output
python3 -m pytest -v
```

### Code Quality

```bash
# Format code
python3 -m ruff format src tests

# Lint
python3 -m ruff check src tests

# Type check
python3 -m mypy src

# Run all quality checks
make quality
```

### Pre-commit Hook (Optional)

To automatically run tests and quality checks before each commit:

```bash
cp pre-commit-hook.sh .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

This ensures all commits pass tests, formatting, linting, and type checking.

## License

MIT License - see LICENSE file for details.

## Assumptions and Design Decisions

1. **Topological Sorting**: Uses Python's standard library `graphlib.TopologicalSorter` for reliable dependency resolution
2. **Error Handling**: Raises clear exceptions for missing dependencies and circular references
3. **YAML Structure**: Jobs without dependencies can have null value or empty dependencies list
4. **Execution Order**: Returns one valid topological order (multiple valid orders may exist)
5. **Job Names**: Case-sensitive, must be valid YAML keys

## Known Limitations

- Does not support parallel execution planning
- Single dependency graph per queue instance
