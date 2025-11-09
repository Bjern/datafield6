@echo off
REM Windows batch script to run all quality checks

echo Running ruff linter...
uv run ruff check .
if %ERRORLEVEL% neq 0 (
    echo Ruff check failed!
    exit /b 1
)

echo Running mypy type checker...
uv run mypy src/tracker_gg
if %ERRORLEVEL% neq 0 (
    echo Mypy check failed!
    exit /b 1
)

echo Running tests...
uv run pytest
if %ERRORLEVEL% neq 0 (
    echo Tests failed!
    exit /b 1
)

echo All checks passed!
