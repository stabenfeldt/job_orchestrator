# Copilot Instructions - Clean Code & TDD Principles

This document defines the development standards and practices for this project,
based on Robert C. Martin's Clean Code principles and Test-Driven Development
methodology.

## Core Principles

### 1. Clean Code (Robert C. Martin)

#### Meaningful Names

- Use intention-revealing names
- Avoid disinformation and encodings
- Make meaningful distinctions
- Use pronounceable, searchable names
- Class names: nouns (e.g., `JobOrchestrator`, `TopologicalSorter`)
- Method names: verbs (e.g., `execute()`, `validate_dependencies()`)
- One word per concept consistently

#### Functions

- Small! Functions should do ONE thing
- Maximum 20 lines (preferably < 10)
- One level of abstraction per function
- Descriptive names - long is better than cryptic
- Ideal argument count: 0, acceptable: 1-2, avoid: 3+
- No side effects - function does what name says
- Command-Query Separation

#### Comments

- Code should be self-documenting
- Use docstrings for public APIs only
- Avoid redundant comments
- No commented-out code
- TODO comments must have tickets/issues

#### Formatting

- Vertical openness between concepts
- Related code should appear vertically dense
- Dependent functions close together
- Maximum line length: 88 characters (Black default)
- Consistent indentation (4 spaces in Python)

#### Error Handling

- Use exceptions, not error codes
- Custom exceptions for domain errors
- Don't return None - raise or return valid object
- Fail fast with clear error messages

#### Classes

- Single Responsibility Principle (SRP)
- Small classes (< 100 lines ideally)
- High cohesion, low coupling
- Open/Closed Principle - open for extension, closed for modification

#### SOLID Principles

- **S**ingle Responsibility: One reason to change
- **O**pen/Closed: Open for extension, closed for modification
- **L**iskov Substitution: Subtypes must be substitutable
- **I**nterface Segregation: Many specific interfaces > one general
- **D**ependency Inversion: Depend on abstractions

### 2. Test-Driven Development (TDD)

#### Red-Green-Refactor Cycle

1. 🔴 **Red**: Write a failing test first
2. 🟢 **Green**: Write minimal code to pass
3. 🔵 **Refactor**: Clean up while keeping tests green

#### Test-First Workflow

```bash
# 1. Write the test first
echo "Write test in tests/test_feature.py"
pytest tests/test_feature.py  # Should FAIL

# 2. Implement minimal code
echo "Write code in src/module.py"
pytest tests/test_feature.py  # Should PASS

# 3. Refactor if needed
echo "Clean up code"
pytest tests/                 # All tests should PASS

# 4. Commit
git add .
git commit -m "feat: add feature X with tests"
```

#### Test Quality

- Tests are first-class code - apply Clean Code here too
- One assertion per test (or closely related assertions)
- Test one concept per test
- F.I.R.S.T principles:
  - **F**ast: Tests should run quickly
  - **I**ndependent: Tests don't depend on each other
  - **R**epeatable: Same result every time
  - **S**elf-validating: Pass or fail, no manual checking
  - **T**imely: Written just before production code

#### Test Structure (AAA Pattern)

```python
def test_feature():
    # Arrange - Set up test data
    queue = JobOrchestrator()
    
    # Act - Execute the behavior
    result = queue.get_execution_order()
    
    # Assert - Verify the outcome
    assert result == expected
```

#### Test Naming Convention

```python
def test_<unit>_<scenario>_<expected_behavior>():
    """
    Example:
    test_job_queue_with_circular_deps_raises_error()
    test_execute_failed_job_stops_execution()
    """
    pass
```

## Development Workflow

### Pre-Commit Checklist (MANDATORY)

```bash
# 1. Run all tests
pytest tests/ -v
# ✅ All tests must pass

# 2. Check code formatting
black --check src tests
# ✅ Must be formatted

# 3. Run linter
ruff check src tests
# ✅ No linting errors

# 4. Type check
mypy src
# ✅ No type errors

# 5. Check test coverage (optional but recommended)
pytest tests/ --cov=src --cov-report=term-missing
# ✅ Aim for >90% coverage on new code
```

### Commit Guidelines

**NEVER commit when:**

- ❌ Tests are failing
- ❌ Code is not formatted (black)
- ❌ Linter shows errors (ruff)
- ❌ Type checker shows errors (mypy)
- ❌ Build is broken

#### Commit Often

- Make small, atomic commits
- Each commit should represent one logical change
- Commit after each Red-Green-Refactor cycle
- Typical session: 10-20+ commits (not 1-2)

#### Commit Message Format

```text
<type>(<scope>): <subject>

User request: <include the original user request/prompt here>

<body>

<footer>
```

**Types:**

- `feat`: New feature
- `fix`: Bug fix
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `test`: Adding or updating tests
- `docs`: Documentation only changes
- `style`: Formatting, missing semicolons, etc.
- `perf`: Performance improvement
- `chore`: Maintenance tasks

**Examples:**

```bash
git commit -m "test: add test for circular dependency detection

User request: Write tests to verify circular dependencies are detected

Added comprehensive tests for cycle detection in the dependency graph."

git commit -m "feat: implement priority-based job execution

User request: I want to add a priority attribute to the jobs defined in yaml. 
A job with a high number should be executed before those with a low number.

Implementation details:
- Add priority parameter to Job class
- Jobs with higher priority execute first when dependencies allow
- Add 10 comprehensive tests"
```

**Always include the user's original request** in the commit message after the subject line
to provide context about what was asked for and why the change was made.

### Code Review Checklist

Before requesting review, ensure:

- [ ] All tests pass
- [ ] New code has tests (TDD)
- [ ] Code follows Clean Code principles
- [ ] No code smells (long functions, god classes, etc.)
- [ ] Type hints on all functions
- [ ] Docstrings on public APIs
- [ ] No commented-out code
- [ ] No TODO comments without issues
- [ ] Formatting and linting clean
- [ ] Meaningful commit messages

## Specific Guidelines

### Python Style

#### Type Hints (REQUIRED)

```python
# ✅ Good
def add_job(self, name: str, dependencies: Optional[List[str]] = None) -> None:
    """Add a job to the queue."""
    pass

# ❌ Bad
def add_job(self, name, dependencies=None):
    pass
```text

**Docstrings (Public APIs only)**

```python
# ✅ Good
def execute(self, stop_on_failure: bool = True) -> bool:
    """Execute all jobs in dependency order.

    Args:
        stop_on_failure: If True, stop execution on first failure

    Returns:
        True if all jobs succeeded, False otherwise
    """
    pass

# ❌ Bad (unnecessary docstring)
def _internal_helper(self, x: int) -> int:
    """Add one to x."""  # Name is clear enough
    return x + 1
```text

**Function Length**

```python
# ✅ Good (short, does one thing)
def validate_dependencies(self) -> None:
    """Validate that all dependencies reference existing jobs."""
    all_jobs = set(self._jobs.keys())
    
    for job_name, job in self._jobs.items():
        for dep in job.dependencies:
            if dep not in all_jobs:
                raise MissingDependencyError(
                    f"Job '{job_name}' depends on non-existent job '{dep}'"
                )

# ❌ Bad (too long, does multiple things)
def process_everything(self):
    # 50 lines of mixed validation, processing, and output
    pass
```text

**Naming**

```python
# ✅ Good
class JobOrchestrator:
    def get_execution_order(self) -> List[str]:
        pass
    
    def _validate_dependencies(self) -> None:
        pass

# ❌ Bad
class JQ:  # Too short
    def get(self):  # Not descriptive
        pass
    
    def check(self):  # Ambiguous
        pass
```

### Testing Standards

#### Test Coverage Requirements

- New features: 100% coverage
- Bug fixes: Add regression test first (TDD)
- Refactoring: Tests must remain green
- Overall project: Maintain >90%

#### Test Organization

```text
tests/
├── __init__.py
├── test_queue.py          # Unit tests for queue.py
│   ├── TestJobOrchestrator       # Class grouping related tests
│   ├── TestYAMLLoading
│   └── TestJobExecution
├── test_cli.py            # Integration tests for CLI
└── test_integration.py    # End-to-end tests
```text

**Fixtures and Helpers**

```python
# Use pytest fixtures for common setup
@pytest.fixture
def sample_queue() -> JobOrchestrator:
    """Create a queue with sample jobs."""
    queue = JobOrchestrator()
    queue.add_job("job_a")
    queue.add_job("job_b", dependencies=["job_a"])
    return queue

def test_with_fixture(sample_queue: JobOrchestrator) -> None:
    """Test using the fixture."""
    order = sample_queue.get_execution_order()
    assert len(order) == 2
```

### Code Smells to Avoid

**Common Smells:**

- ❌ Long functions (>20 lines)
- ❌ Long parameter lists (>3 parameters)
- ❌ Duplicated code
- ❌ Dead code
- ❌ Comments explaining what (not why)
- ❌ Magic numbers/strings
- ❌ Deeply nested conditionals
- ❌ Feature envy (method uses another class more than its own)
- ❌ Primitive obsession (use objects, not primitives)

**Refactoring Techniques:**

- Extract method
- Extract class
- Rename variable/method/class
- Replace magic number with named constant
- Replace conditional with polymorphism
- Introduce parameter object

## Tools Configuration

### Black (Formatting)

```toml
[tool.black]
line-length = 88
target-version = ['py39']
```

### Ruff (Linting)

```toml
[tool.ruff]
line-length = 88
target-version = "py39"
select = ["E", "F", "I", "N", "W", "UP"]
```

### Mypy (Type Checking)

```toml
[tool.mypy]
python_version = "3.9"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

### Pytest (Testing)

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = "--cov=src --cov-report=term-missing --cov-report=html"
```

## Quick Reference Commands

```bash
# TDD Cycle
pytest tests/test_new_feature.py -v  # Run specific test
pytest tests/ -v                     # Run all tests

# Code Quality
black src tests                      # Format code
ruff check src tests                 # Lint code
mypy src                             # Type check
pytest --cov=src --cov-report=html   # Coverage report

# Pre-commit (run ALL before commit)
black src tests && \
ruff check src tests && \
mypy src && \
pytest tests/ -v

# Git commands (always use --no-pager to avoid hanging)
git --no-pager status                # Check status
git --no-pager diff                  # View changes
git --no-pager log --oneline -5      # View recent commits
git add .                            # Stage changes
git commit -m "type: description"    # Commit
git push                             # Push to remote
```

## Learning Resources

- **Clean Code** by Robert C. Martin
- **Test Driven Development: By Example** by Kent Beck
- **Refactoring** by Martin Fowler
- **The Pragmatic Programmer** by Hunt & Thomas

## Enforcement

These are not suggestions - they are **requirements**:

1. ✅ Tests MUST be written first (TDD)
2. ✅ All tests MUST pass before commit
3. ✅ Code MUST be formatted (black)
4. ✅ Code MUST pass linting (ruff)
5. ✅ Code MUST pass type checking (mypy)
6. ✅ Commits MUST be small and atomic
7. ✅ Code MUST follow Clean Code principles
8. ✅ Public APIs MUST have type hints and docstrings
9. ✅ Git commands MUST use `--no-pager` to prevent interactive pagers

**When in doubt:**

- If it's hard to test, it's poorly designed
- If it's hard to name, it does too many things
- If it's long, it should be split
- If it's duplicated, it should be extracted
- If it needs a comment, the code isn't clear enough

**Git Best Practices:**

- Always use `git --no-pager` for commands that might use a pager
- Examples: `git --no-pager log`, `git --no-pager diff`, `git --no-pager show`
- This prevents commands from hanging in interactive mode

---

*"The only way to go fast is to go well."* - Robert C. Martin
