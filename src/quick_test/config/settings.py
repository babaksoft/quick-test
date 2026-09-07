from pathlib import Path

# Global settings
PROJECT_NAME = "quick_test"
REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
PKG_ROOT = Path(__file__).resolve().parent.parent

# Logging settings
LOG_DIR = REPO_ROOT / "logs"
LOG_FILE = LOG_DIR / f"{PROJECT_NAME}.log"

# LLM settings
LLM_MODEL = "gpt-4o-mini"
