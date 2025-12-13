# TDD & Clean Code - Quick Reference Card

## The TDD Cycle (Red-Green-Refactor)

```bash
🔴 RED    → Write a FAILING test
🟢 GREEN  → Write MINIMAL code to pass
🔵 BLUE   → REFACTOR while keeping tests green
```bash

## Before Every Commit (MANDATORY)

```bash
make pre-commit
```bash

This runs:

- ✅ All tests (must pass)
- ✅ Code formatter (black)
- ✅ Linter (ruff)
- ✅ Type checker (mypy)

## Quick Commands

```bash
# Development Loop
make test              # Run tests
make format            # Format code
make lint              # Check linting
make typecheck         # Type check
make quality           # All quality checks

# TDD helpers
pytest tests/test_feature.py -v    # Run specific test
pytest tests/ -k test_name -v      # Run by name pattern
pytest tests/ --lf -v              # Run last failed

# Commit workflow
git add .
make pre-commit                     # ← MUST pass before commit!
git commit -m "type: description"
git push
```bash

## Clean Code Checklist

### Functions

- [ ] Does ONE thing
- [ ] < 20 lines (ideally < 10)
- [ ] 0-2 parameters (3+ needs refactoring)
- [ ] Descriptive name (verb)
- [ ] No side effects

### Classes  

- [ ] Single responsibility
- [ ] < 100 lines
- [ ] Descriptive name (noun)
- [ ] High cohesion, low coupling

### Names

- [ ] Intention-revealing
- [ ] Pronounceable
- [ ] Searchable
- [ ] No encodings (no `strName`, `iCount`)

### Comments

- [ ] Code is self-documenting
- [ ] Docstrings on public APIs only
- [ ] No commented-out code
- [ ] No redundant comments

### Tests

- [ ] Written FIRST (TDD)
- [ ] One concept per test
- [ ] AAA pattern (Arrange-Act-Assert)
- [ ] Fast, Independent, Repeatable

## Code Smells (Avoid These!)

❌ Long functions (>20 lines)
❌ Long parameter lists (>3)
❌ Duplicated code
❌ Magic numbers/strings
❌ Deep nesting
❌ Dead code
❌ Feature envy

## Commit Message Format

```bash
type(scope): subject

Examples:
  test: add test for circular dependency detection
  feat: implement job execution
  fix: handle missing dependencies correctly
  refactor: extract validation to private method
  docs: update README with examples
```bash

## SOLID Principles

**S** - Single Responsibility (one reason to change)
**O** - Open/Closed (open for extension, closed for modification)
**L** - Liskov Substitution (subtypes must be substitutable)
**I** - Interface Segregation (many specific > one general)
**D** - Dependency Inversion (depend on abstractions)

## Type Hints (Required!)

```python
# ✅ Good
def execute(self, stop_on_failure: bool = True) -> bool:
    pass

# ❌ Bad  
def execute(self, stop_on_failure=True):
    pass
```bash

## Test Structure

```python
def test_feature_scenario_expected():
    """Test description."""
    # Arrange - Set up test data
    queue = JobOrchestrator()
    queue.add_job("test")
    
    # Act - Execute the behavior
    result = queue.get_execution_order()
    
    # Assert - Verify the outcome
    assert result == ["test"]
```bash

## Remember

> "The only way to go fast is to go well." - Uncle Bob

- **Write tests FIRST** (TDD)
- **Commit often** (small, atomic commits)
- **Never commit broken code**
- **Keep functions small**
- **Make code self-documenting**
- **Refactor continuously**

---

For detailed guidelines, see `copilot-instructions.md`
