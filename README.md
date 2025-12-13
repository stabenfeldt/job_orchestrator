# JobOrchestrator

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

```bash
pip install -e .
```text

For development:

```bash
pip install -e ".[dev]"
```text

## Usage

### Command Line

```bash
# Show execution order
job-orchestrator jobs.yaml

# Execute jobs
job-orchestrator jobs.yaml --execute

# Execute with verbose output
job-orchestrator jobs.yaml --execute -v

# Continue on failure
job-orchestrator jobs.yaml --execute --continue-on-failure
```text

### Python API

```python
from job_orchestrator import JobQueue

# From YAML file
queue = JobQueue.from_yaml("jobs.yaml")
order = queue.get_execution_order()
print(order)  # ['foo', 'job_a', 'job_d', 'job_b', 'job_c', 'job_e', 'job_c_2']

# Execute jobs
success = queue.execute()

# Programmatically
queue = JobQueue()
queue.add_job("compile", run="gcc -o app main.c")
queue.add_job("test", dependencies=["compile"], run="./app --test")
order = queue.get_execution_order()
queue.execute()
```text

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
```text

The `run:` field is optional. Jobs without it will be included in dependency resolution but not execute any commands.

## Development

### Running Tests

```bash
pytest
```text

### Code Quality

```bash
# Format code
black src tests

# Lint
ruff check src tests

# Type check
mypy src
```text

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
- No job priority or weight system
