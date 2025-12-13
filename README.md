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
- CLI and Python API support
- Type-safe implementation with full type hints
- Comprehensive test coverage

## Installation

**Requirements:** Python 3.9 or higher

```bash
pip install -e .
```

For development:

```bash
pip install -e ".[dev]"
```

## Usage

### Command Line

```bash
# Show execution order
python3 -m job_orchestrator.cli examples/jobs.yaml

# Execute jobs
python3 -m job_orchestrator.cli examples/jobs.yaml --execute

# Execute with verbose output
python3 -m job_orchestrator.cli examples/jobs.yaml --execute -v

# Continue on failure
python3 -m job_orchestrator.cli examples/jobs.yaml --execute --continue-on-failure
```

### Python API

```python
from job_orchestrator import JobQueue

# From YAML file
queue = JobQueue.from_yaml("examples/jobs.yaml")
order = queue.get_execution_order()
print(order)

# Execute jobs
success = queue.execute()

# Programmatically
queue = JobQueue()
queue.add_job("compile", run="gcc -o app main.c")
queue.add_job("test", dependencies=["compile"], run="./app --test")
order = queue.get_execution_order()
queue.execute()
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
python3 -m black src tests

# Lint
python3 -m ruff check src tests

# Type check
python3 -m mypy src

# Run all quality checks
make quality
```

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
