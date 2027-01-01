from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from quick_test.experiments import DEFAULT_OPENAI_MODEL, ModelId

PROJECT_NAME = "quick_test"
REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PKG_ROOT = Path(__file__).resolve().parent.parent

LOG_DIR = REPO_ROOT / "logs"
LOG_FILE = LOG_DIR / f"{PROJECT_NAME}.log"

LLM_MODEL = DEFAULT_OPENAI_MODEL


class ExperimentSettings(BaseSettings):
    """Local configuration for live labs, read from the environment or .env.

    Attributes:
        openai_api_key:
            OpenAI credential, if supplied.
        quick_test_openai_model:
            Registered model ID to use for OpenAI labs.
        quick_test_ledger_path:
            Path to the local SQLite cost ledger.
    """

    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env", extra="ignore", frozen=True
    )

    openai_api_key: SecretStr | None = Field(
        default=None, min_length=1, description="Credential for the OpenAI API."
    )
    quick_test_openai_model: ModelId = Field(
        default=DEFAULT_OPENAI_MODEL, description="Registered OpenAI model ID."
    )
    quick_test_ledger_path: Path = Field(
        default=REPO_ROOT / ".quick-test" / "experiments.sqlite3",
        description="Path of the local SQLite experiment ledger.",
    )
