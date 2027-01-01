from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

from quick_test.config import settings
from quick_test.openai.tutor import script

QUESTION = "What are text embeddings, and why use cosine similarity with them?"


@pytest.fixture
def create_response(monkeypatch: pytest.MonkeyPatch) -> Mock:
    client = MagicMock()
    monkeypatch.setattr(script, "OpenAI", lambda: client)
    monkeypatch.setattr(script, "load_dotenv", Mock())
    times = iter((1.0, 1.125))
    monkeypatch.setattr(script, "perf_counter", lambda: next(times))
    return client.__enter__.return_value.responses.create


@pytest.mark.parametrize(
    ("level", "guidance"),
    [
        ("Beginner", "one familiar example"),
        ("Intermediate", "including a relevant pitfall"),
        ("Advanced", "discuss trade-offs and limitations"),
    ],
)
def test_tutor_sends_level_specific_instructions_and_reports_metrics(
    level: str,
    guidance: str,
    create_response: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    create_response.return_value = SimpleNamespace(
        output_text="Text embeddings represent text as vectors.",
        usage=SimpleNamespace(input_tokens=50, output_tokens=10, total_tokens=60),
    )

    assert script.main(["--level", level, QUESTION]) == 0

    create_response.assert_called_once()
    request = create_response.call_args.kwargs
    assert request["model"] == settings.LLM_MODEL
    assert request["input"] == QUESTION
    assert request["store"] is False
    assert f"Level: {level}\n" in request["instructions"]
    assert guidance in request["instructions"]
    captured = capsys.readouterr()
    assert captured.out == "Text embeddings represent text as vectors.\n"
    assert captured.err == "Latency: 125 ms\nTokens: 50 input, 10 output, 60 total\n"


def test_tutor_reports_missing_usage(
    create_response: Mock, capsys: pytest.CaptureFixture[str]
) -> None:
    create_response.return_value = SimpleNamespace(output_text="An answer.", usage=None)

    assert script.main(["--level", "beginner", QUESTION]) == 0

    captured = capsys.readouterr()
    assert captured.out == "An answer.\n"
    assert captured.err == "Latency: 125 ms\nTokens: unavailable\n"


@pytest.mark.parametrize(
    ("level", "question", "error"),
    [
        ("expert", QUESTION, "invalid choice"),
        ("beginner", "  ", "question must contain text"),
    ],
)
def test_tutor_rejects_invalid_input_before_creating_a_client(
    level: str,
    question: str,
    error: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    openai = Mock()
    monkeypatch.setattr(script, "OpenAI", openai)

    with pytest.raises(SystemExit) as exc:
        script.main(["--level", level, question])

    assert exc.value.code == 2
    assert error in capsys.readouterr().err
    openai.assert_not_called()
