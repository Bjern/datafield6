# Testing Guide

This project uses comprehensive testing and code quality tools to ensure code reliability and maintainability.

## Quick Start

### Install Dependencies
```bash
uv sync --extra dev
```

### Run All Checks
```bash
# Linux/macOS
make check

# Windows
scripts\check.bat

# Manual (all platforms)
uv run ruff check .
uv run mypy src/tracker_gg
uv run pytest
```

## Testing Tools

### 1. Pytest (Unit Testing)
Tests are located in the `tests/` directory with 84 comprehensive test cases.

**Run tests:**
```bash
uv run pytest
```

**Run with verbose output:**
```bash
uv run pytest -v
```

**Run specific test file:**
```bash
uv run pytest tests/test_models.py
```

**Run with coverage report:**
```bash
uv run pytest --cov=tracker_gg --cov-report=html
# View report at htmlcov/index.html
```

**Test Coverage:**
- Overall: 88%
- models.py: 100%
- config.py: 100%
- discord_webhook.py: 100%
- tracker_api.py: 100%

### 2. Ruff (Linter & Formatter)
Fast Python linter and formatter that replaces multiple tools (flake8, isort, black, etc.).

**Check for linting issues:**
```bash
uv run ruff check .
```

**Auto-fix issues:**
```bash
uv run ruff check --fix .
```

**Format code:**
```bash
uv run ruff format .
```

**Configuration:**
- Location: `pyproject.toml` under `[tool.ruff]`
- Line length: 100
- Enabled rules: pycodestyle, pyflakes, isort, pep8-naming, pyupgrade, flake8-bugbear, etc.

### 3. Mypy (Type Checker)
Static type checker for Python with strict configuration.

**Run type checking:**
```bash
uv run mypy src/tracker_gg
```

**Configuration:**
- Location: `pyproject.toml` under `[tool.mypy]`
- Strict mode enabled
- Requires type annotations for all functions
- Ignores missing imports for `cloudscraper`

## Test Structure

### Test Files
- `tests/conftest.py` - Shared fixtures and test configuration
- `tests/test_models.py` - Data model tests (StatValue, PlayerStats)
- `tests/test_config.py` - Configuration management tests
- `tests/test_tracker_api.py` - Tracker.gg API client tests
- `tests/test_discord_webhook.py` - Discord webhook client tests
- `tests/test_main.py` - Main application and CLI tests

### Key Test Patterns

**Fixtures (in conftest.py):**
```python
@pytest.fixture
def sample_player_stats():
    """Reusable player stats for testing."""
    return PlayerStats(...)
```

**Mocking API Requests:**
```python
@patch("cloudscraper.create_scraper")
def test_api_call(mock_scraper):
    mock_scraper.get.return_value = mock_response
    # Test your code
```

**Environment Isolation:**
```python
def test_config(monkeypatch):
    monkeypatch.setenv("VAR", "value")
    # Test configuration
```

## Continuous Integration

### Pre-commit Checklist
Before committing code, ensure all checks pass:

1. **Linting:** `uv run ruff check .` (all checks passed)
2. **Type checking:** `uv run mypy src/tracker_gg` (no errors)
3. **Tests:** `uv run pytest` (84/84 passed)
4. **Formatting:** `uv run ruff format .` (consistent style)

### Quick Commands (Makefile)

```bash
make install    # Install dependencies
make test       # Run tests with coverage
make lint       # Run ruff linter
make format     # Format code with ruff
make typecheck  # Run mypy type checker
make check      # Run all checks
make clean      # Clean generated files
```

### Windows Commands (scripts/check.bat)

```batch
scripts\check.bat  # Runs lint + typecheck + tests
```

## Writing Tests

### Adding New Tests

1. Create test file: `tests/test_<module>.py`
2. Import necessary modules:
   ```python
   import pytest
   from tracker_gg.module import Class
   ```
3. Write test classes and functions:
   ```python
   class TestMyFeature:
       def test_basic_functionality(self):
           result = my_function()
           assert result == expected
   ```

### Test Naming Convention
- Test files: `test_*.py`
- Test classes: `Test*`
- Test functions: `test_*`

### Best Practices
- Use descriptive test names
- One assertion per test when possible
- Use fixtures for shared setup
- Mock external dependencies (APIs, file I/O)
- Test edge cases and error conditions
- Aim for high code coverage (>90%)

## Troubleshooting

### Common Issues

**Import errors in tests:**
- Ensure you're using `uv run pytest` (not just `pytest`)
- Check that dev dependencies are installed: `uv sync --extra dev`

**Type errors from mypy:**
- Add type annotations to function signatures
- Use `# type: ignore` for unavoidable cases (sparingly)
- Check `pyproject.toml` for mypy configuration

**Linting failures:**
- Run `uv run ruff check --fix .` to auto-fix
- Some issues require manual fixes
- Check `pyproject.toml` for ruff configuration

**Test failures after code changes:**
- Update tests to match new behavior
- Check fixtures and mocks for outdated data
- Verify environment variables are properly isolated

## Coverage Goals

Target coverage: 90%+
Current coverage: 88%

To improve coverage:
1. Add tests for main() function and error paths
2. Test keyboard interrupt handling
3. Test file I/O edge cases
4. Add integration tests

View detailed coverage report:
```bash
uv run pytest --cov=tracker_gg --cov-report=html
# Open htmlcov/index.html in browser
```

## Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [Mypy Documentation](https://mypy.readthedocs.io/)
- [uv Documentation](https://docs.astral.sh/uv/)
