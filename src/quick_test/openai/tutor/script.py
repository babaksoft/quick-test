"""Command-line entry point for the Responses API Tutor."""

import argparse
import sys
from time import perf_counter

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, OpenAI, OpenAIError

from quick_test.config import settings
from quick_test.prompts.tutor import LEVEL_GUIDANCE, TUTOR_PROMPT


def main(argv: list[str] | None = None) -> int:
    """Answer one question and report elapsed API time and token counts."""
    parser = argparse.ArgumentParser(description="Ask the OpenAI Tutor a question.")
    parser.add_argument("question", help="the question to explain")
    parser.add_argument(
        "--level", required=True, type=str.lower, choices=LEVEL_GUIDANCE
    )
    args = parser.parse_args(argv)

    question = args.question.strip()
    if not question:
        parser.error("question must contain text")

    load_dotenv(settings.REPO_ROOT / ".env")
    instructions = TUTOR_PROMPT.format(
        level=args.level.capitalize(), guidance=LEVEL_GUIDANCE[args.level]
    )
    try:
        with OpenAI() as client:
            start = perf_counter()
            response = client.responses.create(
                model=settings.LLM_MODEL,
                instructions=instructions,
                input=question,
                store=False,
            )
            elapsed_ms = (perf_counter() - start) * 1000
    except APIConnectionError:
        print("Could not connect to the OpenAI API.", file=sys.stderr)
        return 1
    except APIStatusError as exc:
        print(f"OpenAI API request failed (HTTP {exc.status_code}).", file=sys.stderr)
        return 1
    except OpenAIError:
        print("Could not initialize OpenAI. Check OPENAI_API_KEY.", file=sys.stderr)
        return 1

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
