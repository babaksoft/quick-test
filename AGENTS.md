# Coding Agent Guide

## Tooling and layout

- Use Python 3.12 and `uv`. Application code lives under `src/quick_test/`,
  tests under `tests/`, and developer automation under `scripts/`.
- Keep shared settings and logging in `config/` and reusable prompts in
  `prompts/`. Keep provider experiments in their integration packages and
  assets beside the demo that uses them, as with `openai/demo/linkedin.pdf`.
- Use absolute imports from `quick_test`. When a package exposes a stable
  public API, export it from its `__init__.py` and use that boundary from
  other packages. Within the owning package, import from the defining module.
- Use Black for formatting, isort with the Black profile for import order,
  Ruff for linting, mypy for type checking, and pytest for tests.

## Development commands

- `uv sync --extra dev` installs the package and all development tools from `uv.lock`.
- `uv run quick-test` runs the package's console entry point.
- `uv run python -m quick_test.openai.demo.script` starts the interactive
  OpenAI demo. Set `OPENAI_API_KEY` in a local `.env` first.
- `uv run pytest -v` runs the test suite.
- `./scripts/check.sh` runs formatting checks, import sorting, linting, type
  checking, and tests. Run it for code changes before handoff.
- `uv build` creates source and wheel distributions.

## Live API calls

- Coding agents may make live API calls only when explicitly asked to.
- For a quick live check, the project maintainer runs the CLI script in a
  separate terminal.

## Python conventions

- Use four-space indentation. Use `snake_case` for modules, functions,
  methods, and variables, `PascalCase` for classes and type aliases, and
  `UPPER_SNAKE_CASE` for constants. Prefix private implementation details
  with a single underscore.
- Annotate parameters and return values on public functions and methods.
  Type private helpers and attributes when it clarifies a contract or helps
  the type checker.
- Write complete Google-style docstrings for every class and callable,
  including private helpers and explicit `__init__` methods. Document public
  class attributes and include arguments, returns or yields, and expected
  exceptions wherever applicable.
- In `Args:`, `Raises:`, and `Attributes:` sections, start each entry's
  description on a new line indented one level beyond the entry name.
  Omit `Args:` when there are no arguments and `Returns:` when there is no
  return value.
- Prefer module-level helpers. Nest a function when it needs a closure or the
  surrounding API calls for it.
- Keep CLI `main` functions focused on orchestration. Define options in a
  private module-level `_arg_parser()` function that returns the parser, put
  individual tasks in private module-level helpers, and report argument
  errors through `parser.error()`.
- Give tool arguments and API contracts explicit schemas at their boundaries.
- For every Pydantic model and settings class, prefer an explicit `Field`
  definition with a description for each field. Include defaults, numeric
  bounds, text length limits, and regex patterns where applicable. Document
  every field in the class docstring's `Attributes` section. Omit
  `model_config` from that section.
- Set `frozen=True` on both Pydantic models and settings. Use
  `extra="forbid"` for models and `extra="ignore"` for settings.
- Maintain model capabilities and pricing in the version-controlled
  `src/quick_test/experiments/model_registry.json` package resource.
  Validate it with the Pydantic registry schema when loading it.

## Labs and app boundaries

- Start each feature in a self-contained lab under `src/quick_test/`. Follow
  the order in [PLAN.md](PLAN.md), with one main behavior and a check per slice.
- When a lab graduates to the app, follow
  `UI → API Client → API → Service → Infrastructure Adapter → Persistence`.
  Put inbound adapters under `api/` and `ui/` and outbound adapters under
  `infrastructure/`. Keep services focused on one use case.
- When PostgreSQL arrives, keep persistence adapters and storage models in
  infrastructure. Keep database access out of service logic and document
  stored fields whose meaning, units, or lifecycle need explanation.

## Test conventions

- Name files `test_*.py` and test functions `test_*`. Mirror the source
  layout under `tests/`, for example `tests/openai/test_client.py`.
- Add focused tests for new behavior and bug fixes. Keep unit tests
  deterministic by mocking model calls, network access, sleeps, and console
  input. Use synthetic credentials when testing configuration.
- Keep test data and fake setup in fixtures or private module-level helpers
  when sharing them improves readability. Exercise the behavior and make
  assertions in the test function.

## Change policy

- Keep changes small and independently verifiable. Separate generated or
  mechanical edits from behavior changes. Preserve unrelated user changes
  and run `git diff --check` before handoff.
- Update the README when setup or usage changes and the plan when a slice
  finishes or priorities change. Introduce provider, framework, and
  persistence abstractions in the slices that need them.
- Keep secrets out of committed files, logs, and tool inputs and outputs.
  Use names and safe placeholders in `.env.example` if one is added.
- Keep `master` as the default branch. Create branches, commits, tags, or
  pull requests and push changes only when the user requests those actions.
- Use short, imperative commit subjects. PRs should explain the change and
  motivation, list validation commands, link relevant issues, and call out
  configuration or dependency changes. Include screenshots or captured
  terminal output for user-visible changes where helpful.
