import sqlite3
from contextlib import closing
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest
from openai import APIConnectionError
from pydantic import SecretStr
from pydantic_settings import SettingsConfigDict

from quick_test.config.settings import ExperimentSettings
from quick_test.openai.tutor import script

QUESTION = "What are text embeddings, and why use cosine similarity with them?"
OTHER_QUESTION = "Why do databases use indexes?"


class _TestSettings(ExperimentSettings):
    """Use experiment settings without reading the local .env file."""

    model_config = SettingsConfigDict(env_file=None)


@pytest.fixture(autouse=True)
def ledger_path(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Configure the Tutor to use a temporary ledger and synthetic credential.

    Args:
        monkeypatch:
            Fixture for replacing the Tutor's settings loader.
        tmp_path:
            Isolated directory for each test.

    Returns:
        Path at which the Tutor will create the ledger.
    """
    path = tmp_path / "experiments.sqlite3"
    config = _TestSettings(
        openai_api_key=SecretStr("test-key"),
        quick_test_openai_model="gpt-6-luna",
        quick_test_ledger_path=path,
    )
    monkeypatch.setattr(script, "ExperimentSettings", lambda: config)
    return path


@pytest.fixture
def openai_client(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Replace the OpenAI client and clock with deterministic doubles.

    Args:
        monkeypatch:
            Fixture for patching the Tutor module.

    Returns:
        Mock for the OpenAI client constructor.
    """
    openai = Mock(return_value=MagicMock())
    monkeypatch.setattr(script, "OpenAI", openai)
    times = iter((1.0, 1.125))
    monkeypatch.setattr(script, "perf_counter", lambda: next(times))
    return openai


@pytest.fixture
def create_response(openai_client: Mock) -> Mock:
    """Expose the mocked Responses API method.

    Args:
        openai_client:
            Mock constructor for the context-managed OpenAI client.

    Returns:
        Mock for creating a response.
    """
    return openai_client.return_value.__enter__.return_value.responses.create


def _ledger_row(path: Path) -> sqlite3.Row:
    """Read the single attempt written by a Tutor test.

    Args:
        path:
            Path to the test ledger database.

    Returns:
        The attempt record.

    Raises:
        AssertionError:
            If the ledger does not contain exactly one attempt.
    """
    with closing(sqlite3.connect(path)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute("SELECT * FROM api_attempts").fetchall()
        assert len(rows) == 1
        return rows[0]


@pytest.mark.parametrize("question", [QUESTION, OTHER_QUESTION])
@pytest.mark.parametrize(
    ("level", "guidance"),
    [
        ("Beginner", "one familiar example"),
        ("Intermediate", "including a relevant pitfall"),
        ("Advanced", "discuss trade-offs and limitations"),
    ],
)
def test_tutor_preserves_topic_independent_level_guidance_and_records_usage(
    level: str,
    guidance: str,
    question: str,
    openai_client: Mock,
    create_response: Mock,
    ledger_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify level guidance, request settings, and settled cost for each topic."""
    create_response.return_value = SimpleNamespace(
        output_text="An answer.",
        usage=SimpleNamespace(
            input_tokens=50,
            output_tokens=10,
            total_tokens=60,
            input_tokens_details=SimpleNamespace(
                cached_tokens=5, cache_write_tokens=10
            ),
        ),
    )

    assert script.main(["--level", level, question]) == 0

    openai_client.assert_called_once()
    assert openai_client.call_args.kwargs["max_retries"] == 0
    create_response.assert_called_once()
    request = create_response.call_args.kwargs
    assert request["model"] == "gpt-6-luna"
    assert request["input"] == question
    assert request["store"] is False
    assert request["max_output_tokens"] == 2_048
    assert request["service_tier"] == "default"
    assert request["prompt_cache_options"] == {"ttl": "30m"}
    assert f"Level: {level}\n" in request["instructions"]
    assert guidance in request["instructions"]
    assert "cosine" not in request["instructions"].lower()
    assert "embedding" not in request["instructions"].lower()
    captured = capsys.readouterr()
    assert captured.out == "An answer.\n"
    assert captured.err == "Latency: 125 ms\nTokens: 50 input, 10 output, 60 total\n"

    row = _ledger_row(ledger_path)
    assert row["model_id"] == "gpt-6-luna"
    assert row["pricing_as_of"] == "2027-01-01"
    assert row["status"] == "recorded"
    assert row["cache_write_tokens"] == 10
    assert Decimal(row["cost_usd"]) == Decimal("0.0000098")
    assert Decimal(row["reserved_usd"]) > Decimal(row["cost_usd"])
    assert Decimal(row["budget_usd"]) == Decimal("0.05")


def test_tutor_reports_missing_usage(
    create_response: Mock, ledger_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Keep the reservation when a successful response omits usage."""
    create_response.return_value = SimpleNamespace(output_text="An answer.", usage=None)

    assert script.main(["--level", "beginner", QUESTION]) == 0

    captured = capsys.readouterr()
    assert captured.out == "An answer.\n"
    assert captured.err == "Latency: 125 ms\nTokens: unavailable\n"
    row = _ledger_row(ledger_path)
    assert row["status"] == "unreported"
    assert row["cost_usd"] is None
    assert Decimal(row["reserved_usd"]) > 0


def test_tutor_denies_over_budget_before_opening_client(
    openai_client: Mock, ledger_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Record a denial before opening a client when the estimate exceeds the budget."""
    assert script.main(["--level", "beginner", "--budget", "0.001", QUESTION]) == 1

    openai_client.assert_not_called()
    assert "Budget denied" in capsys.readouterr().err
    row = _ledger_row(ledger_path)
    assert row["status"] == "denied"
    assert row["cost_usd"] == "0"
    assert row["budget_usd"] == "0.001"


def test_tutor_keeps_reservation_on_connection_failure(
    create_response: Mock, ledger_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Retain the reservation if a connection failure leaves spend unresolved."""
    create_response.side_effect = APIConnectionError(request=Mock())

    assert script.main(["--level", "beginner", QUESTION]) == 1

    create_response.assert_called_once()
    assert "Could not connect" in capsys.readouterr().err
    row = _ledger_row(ledger_path)
    assert row["status"] == "failed"
    assert row["cost_usd"] is None
    assert Decimal(row["reserved_usd"]) > 0


@pytest.mark.parametrize(
    ("args", "error"),
    [
        (["--level", "expert", QUESTION], "invalid choice"),
        (["--level", "beginner", "  "], "question must contain text"),
        (["--level", "beginner", "--budget", "NaN", QUESTION], "nonnegative amount"),
        (["--level", "beginner", "--budget", "-1", QUESTION], "nonnegative amount"),
    ],
)
def test_tutor_rejects_invalid_input_before_creating_a_client(
    args: list[str],
    error: str,
    openai_client: Mock,
    ledger_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Reject invalid inputs with argparse before creating a client or ledger."""
    with pytest.raises(SystemExit) as exc:
        script.main(args)

    assert exc.value.code == 2
    assert error in capsys.readouterr().err
    openai_client.assert_not_called()
    assert not ledger_path.exists()
