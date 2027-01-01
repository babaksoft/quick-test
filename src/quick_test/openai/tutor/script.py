"""Command-line entry point for the Responses API Tutor."""

import argparse
import sqlite3
import sys
from decimal import Decimal
from time import perf_counter

from openai import APIConnectionError, APIStatusError, OpenAI, OpenAIError
from openai.types.responses import Response, ResponseUsage
from pydantic import ValidationError

from quick_test.config.settings import ExperimentSettings
from quick_test.experiments import (
    DEFAULT_BUDGET,
    MODEL_REGISTRY,
    BudgetError,
    ExperimentLedger,
    ModelSpec,
    RunBudget,
    TokenUsage,
    parse_budget,
)
from quick_test.prompts.tutor import LEVEL_GUIDANCE, TUTOR_PROMPT

_MAX_OUTPUT_TOKENS = 2_048
_TEXT_FRAMING_ALLOWANCE = 256


def main(argv: list[str] | None = None) -> int:
    """Answer one question and report elapsed API time and token counts.

    Args:
        argv:
            CLI arguments, or None to read the process arguments.

    Returns:
        Zero after printing an answer, or one if the run fails.

    Raises:
        SystemExit:
            If argument parsing handles help or rejects input or settings.
    """
    parser = _arg_parser()
    args = parser.parse_args(argv)
    question = args.question.strip()
    if not question:
        parser.error("question must contain text")

    try:
        config = ExperimentSettings()
    except ValidationError:
        parser.error("check the OpenAI API key, model ID, and ledger path settings")

    model = MODEL_REGISTRY.get(("openai", config.quick_test_openai_model))
    if model is None:
        parser.error("the configured OpenAI model has no registered pricing profile")

    instructions = TUTOR_PROMPT.format(
        level=args.level.capitalize(), guidance=LEVEL_GUIDANCE[args.level]
    )
    return _run_tutor(question, instructions, args.budget, config, model)


def _arg_parser() -> argparse.ArgumentParser:
    """Build the Tutor's CLI parser.

    Returns:
        The parser with question, learner level, and budget arguments.
    """
    parser = argparse.ArgumentParser(description="Ask the OpenAI Tutor a question.")
    parser.add_argument("question", help="the question to explain")
    parser.add_argument(
        "--level", required=True, type=str.lower, choices=LEVEL_GUIDANCE
    )
    parser.add_argument(
        "--budget",
        type=parse_budget,
        default=DEFAULT_BUDGET,
        help="maximum estimated spend in USD for this run (default: %(default)s)",
    )
    return parser


def _run_tutor(
    question: str,
    instructions: str,
    limit: Decimal,
    config: ExperimentSettings,
    model: ModelSpec,
) -> int:
    """Run the budgeted request and report its result or operational error.

    Args:
        question:
            Learner's question.
        instructions:
            Tutor instructions for the chosen level.
        limit:
            Budget for this invocation in USD.
        config:
            OpenAI credential and ledger location.
        model:
            Selected model and rate profile.

    Returns:
        Zero after printing an answer, or one after reporting a failure.
    """
    try:
        ledger = ExperimentLedger(config.quick_test_ledger_path)
        budget = RunBudget(limit, ledger, "openai.tutor")
        response, elapsed_ms = _request_answer(
            question, instructions, config, model, budget
        )
    except BudgetError as exc:
        print(f"Budget denied: {exc}", file=sys.stderr)
        return 1
    except (OSError, sqlite3.Error):
        print("Could not write the local experiment ledger.", file=sys.stderr)
        return 1
    except APIConnectionError:
        print("Could not connect to the OpenAI API.", file=sys.stderr)
        return 1
    except APIStatusError as exc:
        print(f"OpenAI API request failed (HTTP {exc.status_code}).", file=sys.stderr)
        return 1
    except OpenAIError:
        print("Could not initialize OpenAI. Check OPENAI_API_KEY.", file=sys.stderr)
        return 1

    return _report_answer(response, elapsed_ms)


def _request_answer(
    question: str,
    instructions: str,
    config: ExperimentSettings,
    model: ModelSpec,
    budget: RunBudget,
) -> tuple[Response, float]:
    """Reserve spend, send one Tutor request, and reconcile reported usage.

    Args:
        question:
            Learner's question.
        instructions:
            Tutor instructions for the chosen level.
        config:
            Settings supplying the OpenAI credential.
        model:
            Model and rates used to price the request.
        budget:
            Run budget and ledger for the request.

    Returns:
        The API response and request latency in milliseconds.

    Raises:
        BudgetError:
            If the request exceeds the token limits or available budget.
        OpenAIError:
            If the client fails to initialize or the request fails.
        OSError:
            If the ledger cannot be accessed.
        sqlite3.Error:
            If SQLite cannot record or settle the attempt.
    """
    input_estimate = (
        len(question.encode("utf-8"))
        + len(instructions.encode("utf-8"))
        + _TEXT_FRAMING_ALLOWANCE
    )
    with budget.reserve(
        model, input_tokens=input_estimate, max_output_tokens=_MAX_OUTPUT_TOKENS
    ) as reservation:
        api_key = config.openai_api_key
        with OpenAI(
            api_key=api_key.get_secret_value() if api_key else None,
            base_url="https://api.openai.com/v1",
            max_retries=0,
        ) as client:
            start = perf_counter()
            response = client.responses.create(
                model=model.model_id,
                instructions=instructions,
                input=question,
                max_output_tokens=_MAX_OUTPUT_TOKENS,
                reasoning={"effort": "none"},
                service_tier="default",
                prompt_cache_options={"ttl": "30m"},
                truncation="disabled",
                store=False,
            )
            elapsed_ms = (perf_counter() - start) * 1000
            if response.usage is not None:
                reservation.record_usage(_token_usage(response.usage))
    return response, elapsed_ms


def _token_usage(usage: ResponseUsage) -> TokenUsage:
    """Extract billing counts from the provider's usage record.

    Args:
        usage:
            Token counts reported by the Responses API.

    Returns:
        Token counts for ledger accounting, with absent cache details left unset.
    """
    details = getattr(usage, "input_tokens_details", None)
    return TokenUsage(
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
        cached_input_tokens=getattr(details, "cached_tokens", None),
        cache_write_tokens=getattr(details, "cache_write_tokens", None),
    )


def _report_answer(response: Response, elapsed_ms: float) -> int:
    """Print the response metrics and answer.

    Args:
        response:
            API response containing answer text and optional usage.
        elapsed_ms:
            Request latency in milliseconds.

    Returns:
        Zero if the response contains an answer, or one if the text is empty.
    """
    print(f"Latency: {elapsed_ms:.0f} ms", file=sys.stderr)
    usage = response.usage
    if usage is None:
        print("Tokens: unavailable", file=sys.stderr)
    else:
        print(
            f"Tokens: {usage.input_tokens} input, {usage.output_tokens} output, "
            f"{usage.total_tokens} total",
            file=sys.stderr,
        )

    answer = response.output_text.strip()
    if not answer:
        print("OpenAI returned no answer text.", file=sys.stderr)
        return 1
    print(answer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
