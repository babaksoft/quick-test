# Quick Test

A small Python playground for trying AI APIs, agent frameworks, prompts, and
supporting utilities without turning each experiment into a separate project.
The repository currently contains an OpenAI Responses API demo and package
placeholders for future LlamaIndex and CrewAI experiments.

## Stack

- Python 3.12 with a `src/` package layout
- [uv](https://docs.astral.sh/uv/) for environments, dependencies, and builds
- OpenAI Python SDK and OpenAI Agents SDK
- `python-dotenv` for local environment configuration
- Pytest, Black, isort, Ruff, and mypy for development checks
- JupyterLab and Notebook for interactive experiments

## Setup

Install the project and development dependencies:

```bash
uv sync --extra dev
```

Create a local `.env` file for API-backed examples:

```dotenv
OPENAI_API_KEY=your-api-key
```

Do not commit `.env` or API credentials.

## Running Experiments

Run the basic package entry point:

```bash
uv run quick-test
```

Run the interactive OpenAI demo:

```bash
uv run python -m quick_test.openai.demo.script
```

The demo exercises streaming text, image and document inputs, file uploads,
web search, and local function calling. It makes live API requests and may
incur usage charges. Edit the calls in `src/quick_test/openai/demo/script.py`
when you want to run only a subset of the examples. The configured model is
defined in `src/quick_test/config/settings.py`.

Start an interactive notebook environment with:

```bash
uv run jupyter lab
```

## Project Layout

```text
src/quick_test/
├── config/       # Shared settings and logging
├── openai/       # OpenAI experiments and demo assets
├── prompts/      # Reusable prompt text
├── llama_index/  # Placeholder for LlamaIndex experiments
└── crewai/       # Placeholder for CrewAI experiments
tests/            # Pytest suite
scripts/check.sh  # Full local quality check
```

## Development

Run the tests alone with `uv run pytest -v`. Before committing, run the full
check suite:

```bash
./scripts/check.sh
```

This verifies formatting, import order, linting, type checking, and tests.
Build distributable artifacts with `uv build`.
