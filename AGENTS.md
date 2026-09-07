# Repository Guidelines

## Project Structure & Module Organization

Application code lives under `src/quick_test/`. Shared configuration and logging are in `config/`; provider experiments are grouped by integration (`openai/`, `llama_index/`, and `crewai/`); reusable prompt text belongs in `prompts/`. Keep provider-specific assets beside the demo that consumes them, as with `openai/demo/linkedin.pdf`. Tests live in `tests/` and should mirror the package structure when coverage expands. Developer automation is kept in `scripts/`.

## Build, Test, and Development Commands

- `uv sync --extra dev` installs the package and all development tools from `uv.lock`.
- `uv run quick-test` runs the package's console entry point.
- `uv run python -m quick_test.openai.demo.script` starts the interactive OpenAI demo; set `OPENAI_API_KEY` in a local `.env` first.
- `uv run pytest -v` runs the test suite.
- `./scripts/check.sh` runs formatting checks, import sorting, linting, type checking, and tests in the same sequence expected before review.
- `uv build` creates source and wheel distributions.

## Coding Style & Naming Conventions

Target Python 3.12 and use four-space indentation. Black defines formatting, isort (with the Black profile) orders imports, Ruff performs linting, and mypy checks types. Use `snake_case` for modules, functions, and variables; `PascalCase` for classes; and `UPPER_SNAKE_CASE` for constants. Add type annotations to public functions and keep prompts or configuration values out of client logic when they can be shared.

## Testing Guidelines

Pytest discovers tests under `tests/`. Name files `test_*.py` and test functions `test_*`; organize new tests to parallel their source module, for example `tests/openai/test_client.py`. Keep unit tests deterministic: mock OpenAI calls, network access, sleeps, and console input. Run `uv run pytest -v` during development and the full `./scripts/check.sh` before opening a pull request. No numeric coverage threshold is currently configured, but new behavior and bug fixes should include focused tests.

## Commit & Pull Request Guidelines

Recent history uses short, imperative, sentence-case subjects such as `Add basic OpenAI demo`. Keep each commit focused and avoid committing `.env`, API keys, generated logs, or unrelated artifacts. Pull requests should explain the change and motivation, list validation commands, link relevant issues, and call out configuration or dependency changes. Include screenshots or captured terminal output when behavior is user-visible.
