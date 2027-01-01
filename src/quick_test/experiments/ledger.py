"""Local SQLite records for individual experiment requests."""

import sqlite3
from contextlib import closing
from decimal import Decimal
from pathlib import Path

from quick_test.experiments.models import ModelSpec, TokenUsage

_SCHEMA = """
CREATE TABLE IF NOT EXISTS api_attempts (
    id INTEGER PRIMARY KEY,
    run_id TEXT NOT NULL,
    experiment TEXT NOT NULL,
    started_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    provider TEXT NOT NULL,
    model_id TEXT NOT NULL,
    pricing_as_of TEXT NOT NULL,
    budget_usd TEXT NOT NULL,
    reserved_usd TEXT NOT NULL,
    cost_usd TEXT,
    status TEXT NOT NULL,
    input_tokens INTEGER,
    cached_input_tokens INTEGER,
    cache_write_tokens INTEGER,
    output_tokens INTEGER
)
"""


class ExperimentLedger:
    """Persist reservations before dispatch and reconcile them after each call.

    USD amounts are stored as decimal text to avoid rounding in SQLite.
    A pending row after an interrupted process represents unresolved spend.
    """

    def __init__(self, path: Path) -> None:
        """Open or initialize the ledger database.

        Args:
            path:
                SQLite database path. Missing parent directories are created.

        Raises:
            OSError:
                If the parent directory cannot be created.
            sqlite3.Error:
                If SQLite cannot open or initialize the database.
        """
        self._path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path)) as db, db:
            db.execute(_SCHEMA)

    def start(
        self,
        *,
        run_id: str,
        experiment: str,
        model: ModelSpec,
        limit: Decimal,
        reservation: Decimal,
        allowed: bool,
    ) -> int:
        """Write a pending or denied attempt.

        Args:
            run_id:
                Identifier shared by the attempts in one invocation.
            experiment:
                Name of the experiment making the request.
            model:
                Model and pricing information for the request.
            limit:
                Run budget in USD.
            reservation:
                Estimated cost to reserve in USD.
            allowed:
                Whether the run budget authorized the request.

        Returns:
            The generated SQLite row ID for the attempt.

        Raises:
            sqlite3.Error:
                If SQLite cannot write the attempt.
        """
        with closing(sqlite3.connect(self._path)) as db, db:
            cursor = db.execute(
                """INSERT INTO api_attempts
                   (run_id, experiment, provider, model_id, pricing_as_of,
                    budget_usd, reserved_usd, cost_usd, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    run_id,
                    experiment,
                    model.provider,
                    model.model_id,
                    model.pricing.as_of.isoformat(),
                    str(limit),
                    str(reservation if allowed else Decimal(0)),
                    None if allowed else "0",
                    "pending" if allowed else "denied",
                ),
            )
            assert cursor.lastrowid is not None
            return cursor.lastrowid

    def finish(
        self,
        row_id: int,
        *,
        status: str,
        cost: Decimal | None,
        usage: TokenUsage | None,
    ) -> None:
        """Save the outcome of an attempt.

        Args:
            row_id:
                SQLite row ID returned when the attempt was started.
            status:
                Final ledger outcome.
            cost:
                Calculated cost in USD, if known.
            usage:
                Provider-reported token counts, if available.

        Raises:
            sqlite3.Error:
                If SQLite cannot update the attempt.
        """
        with closing(sqlite3.connect(self._path)) as db, db:
            db.execute(
                """UPDATE api_attempts SET status = ?, cost_usd = ?, input_tokens = ?,
                   cached_input_tokens = ?, cache_write_tokens = ?, output_tokens = ?
                   WHERE id = ?""",
                (
                    status,
                    str(cost) if cost is not None else None,
                    usage.input_tokens if usage is not None else None,
                    usage.cached_input_tokens if usage is not None else None,
                    usage.cache_write_tokens if usage is not None else None,
                    usage.output_tokens if usage is not None else None,
                    row_id,
                ),
            )
