from decimal import Decimal
from pathlib import Path

import pytest

from quick_test.experiments import (
    DEFAULT_OPENAI_MODEL,
    MODEL_REGISTRY,
    BudgetError,
    ExperimentLedger,
    RunBudget,
    TokenUsage,
)

MODEL = MODEL_REGISTRY["openai", DEFAULT_OPENAI_MODEL]


def test_run_budget_releases_unused_spend_and_keeps_unreported_reservations(
    tmp_path: Path,
) -> None:
    """Release unused funds after settlement and retain them for unknown usage."""
    budget = RunBudget(
        Decimal("0.002"), ExperimentLedger(tmp_path / "costs.sqlite3"), "test"
    )
    with budget.reserve(MODEL, input_tokens=0, max_output_tokens=3_000) as attempt:
        attempt.record_usage(
            TokenUsage(
                input_tokens=0,
                output_tokens=1_000,
                cached_input_tokens=0,
                cache_write_tokens=0,
            )
        )

    with budget.reserve(MODEL, input_tokens=0, max_output_tokens=3_000):
        pass

    with (
        pytest.raises(BudgetError, match="remaining"),
        budget.reserve(MODEL, input_tokens=0, max_output_tokens=1),
    ):
        pytest.fail("Unreported usage must keep its reservation.")


def test_run_budget_uses_long_context_pricing(tmp_path: Path) -> None:
    """Use the higher reservation rate only above the long-context threshold."""
    budget = RunBudget(
        Decimal("0.06"), ExperimentLedger(tmp_path / "costs.sqlite3"), "test"
    )
    with (
        pytest.raises(BudgetError, match="remaining"),
        budget.reserve(MODEL, input_tokens=272_001, max_output_tokens=1),
    ):
        pytest.fail("Long context needs the higher reservation rates.")

    with budget.reserve(MODEL, input_tokens=272_000, max_output_tokens=1):
        pass


def test_run_budget_rejects_requests_that_exceed_context(tmp_path: Path) -> None:
    """Reject a request when its combined token limits exceed the context window."""
    budget = RunBudget(Decimal(1), ExperimentLedger(tmp_path / "costs.sqlite3"), "test")
    with (
        pytest.raises(BudgetError, match="token limits"),
        budget.reserve(MODEL, input_tokens=MODEL.context_window, max_output_tokens=1),
    ):
        pytest.fail("Input and output together must fit the context limit.")
