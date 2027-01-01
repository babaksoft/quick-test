# Quick Test

A small Python playground for trying AI APIs, agent frameworks, prompts, and
supporting utilities without turning each experiment into a separate project.
The repository currently contains an OpenAI Responses API demo, a Tutor lab,
and package placeholders for future LlamaIndex and CrewAI experiments.

## Project Vision

Build a small multi-agent chat to learn agentic AI and the engineering skills
needed to run it. Three roles support learning, practice, and interview prep:

- **Tutor** explains software, ML, and AI engineering concepts at Beginner,
  Intermediate, and Advanced levels.
- **Mentor** gives small runnable examples of AI concepts, frameworks, SDKs,
  and tasks, with complexity matched to the learner's level.
- **Interviewer** provides interview questions and sample answers, runs mock
  interviews, and tracks progress across sessions.

Start each feature in a self-contained Python lab. As the labs mature, bring
them into one chat with PostgreSQL persistence. Give operators request traces
in Phoenix, metrics in Prometheus, and diagnostic events in PostgreSQL.

See [PLAN.md](PLAN.md) for the first slices and the backlog.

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

Run the same question at all three levels to compare Tutor answers.

```bash
for level in beginner intermediate advanced; do
  uv run python -m quick_test.openai.tutor.script --level "$level" \
    "What are text embeddings, and why use cosine similarity with them?"
done
```

Each invocation uses `OPENAI_API_KEY` and makes a live Responses API call
with the configured model. The answer goes to stdout. The request latency
in milliseconds and the input, output, and total token counts go to stderr.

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
