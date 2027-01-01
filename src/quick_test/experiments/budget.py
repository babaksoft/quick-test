"""Per-run authorization and reconciliation for experiment requests."""

from argparse import ArgumentTypeError
from collections.abc import Generator
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation
from threading import Lock
from uuid import uuid4

from quick_test.experiments.ledger import ExperimentLedger
from quick_test.experiments.models import ModelSpec, TokenUsage

DEFAULT_BUDGET = Decimal("0.05")


class BudgetError(Exception):
    """The request cannot be covered by the run's available budget."""


def parse_budget(value: str) -> Decimal:
    """Parse a finite, nonnegative USD amount from the CLI.

    Args:
        value:
            Amount as supplied to the budget option.

    Returns:
        The budget in USD.

    Raises:
        ArgumentTypeError:
            If the value is invalid, negative, or non-finite.
    """
    try:
        amount = Decimal(value)
    except InvalidOperation as exc:
        raise ArgumentTypeError("budget must be a nonnegative amount in USD") from exc
    if not amount.is_finite() or amount < 0:
        raise ArgumentTypeError("budget must be a nonnegative amount in USD")
    return amount


class ReservedRequest:
    """Usage and outcome of a request that has passed the budget check.

    Attributes:
        status:
            Ledger outcome of the request, initially unreported.
        cost:
            Calculated cost in USD, if the billing breakdown is available.
        usage:
            Provider-reported token counts, if available.
    """

    def __init__(self, model: ModelSpec) -> None:
        """Create an unsettled reservation.

        Args:
            model: Model whose pricing applies to this request.
        """
        self._model = model
        self.status = "unreported"
        self.cost: Decimal | None = None
        self.usage: TokenUsage | None = None

    def record_usage(self, usage: TokenUsage) -> None:
        """Reconcile the reservation using provider-reported token counts.

        Args:
            usage:
                Token counts reported for the reserved request.

        Raises:
            ValueError:
                If the cache counts exceed total input tokens.
        """
        self.usage = usage
        self.cost = self._model.pricing.rates_for(usage.input_tokens).cost(usage)
        if self.cost is not None:
            self.status = "recorded"


class RunBudget:
    """Keep booked or unresolved spend within one CLI invocation."""

    def __init__(
        self, limit: Decimal, ledger: ExperimentLedger, experiment: str
    ) -> None:
        """Start a new budget for one CLI invocation.

        Args:
            limit:
                Maximum estimated spend for this run, in USD.
            ledger:
                Local ledger for recording request attempts.
            experiment:
                Experiment name to record with each attempt.

        Raises:
            ValueError:
                If the budget is negative or non-finite.
        """
        if not limit.is_finite() or limit < 0:
            raise ValueError("Budget must be a finite nonnegative USD amount.")
        self._limit = limit
        self._remaining = limit
        self._ledger = ledger
        self._experiment = experiment
        self._run_id = uuid4().hex
        self._lock = Lock()

    @contextmanager
    def reserve(
        self, model: ModelSpec, *, input_tokens: int, max_output_tokens: int
    ) -> Generator[ReservedRequest]:
        """Reserve funds for one text request and settle on context exit.

        Args:
            model:
                Model to use for the request.
            input_tokens:
                Conservative estimate of the input token count.
            max_output_tokens:
                Output token cap enforced by the provider request.

        Yields:
            The authorized request for recording provider-reported token usage.
            Missing usage leaves the reservation charged against this run.

        Raises:
            BudgetError:
                If the request exceeds the token limits or available budget.
            OSError:
                If the ledger cannot be accessed.
            sqlite3.Error:
                If SQLite cannot record or settle the attempt.
        """
        if (
            input_tokens < 0
            or not 1 <= max_output_tokens <= model.max_output_tokens
            or input_tokens + max_output_tokens > model.context_window
        ):
            raise BudgetError("Request exceeds the model's token limits.")

        rates = model.pricing.rates_for(input_tokens)
        # Assume the most expensive input category and no cache-read discount.
        reservation = (
            input_tokens * max(rates.input, rates.cache_write, rates.cached_input)
            + max_output_tokens * rates.output
        ) / Decimal(1_000_000)

        with self._lock:
            allowed = self._limit > 0 and reservation <= self._remaining
            row_id = self._ledger.start(
                run_id=self._run_id,
                experiment=self._experiment,
                model=model,
                limit=self._limit,
                reservation=reservation,
                allowed=allowed,
            )
            if not allowed:
                raise BudgetError(
                    f"Request needs ${reservation:f}, with "
                    f"${max(Decimal(0), self._remaining):f} remaining."
                )
            self._remaining -= reservation

        request = ReservedRequest(model)
        try:
            yield request
        except BaseException:
            request.status = "failed"
            raise
        finally:
            with self._lock:
                if request.cost is not None:
                    self._remaining += reservation - request.cost
                self._ledger.finish(
                    row_id,
                    status=request.status,
                    cost=request.cost,
                    usage=request.usage,
                )
