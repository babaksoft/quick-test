from __future__ import annotations

import logging

from dotenv import load_dotenv

from quick_test.config import settings
from quick_test.config.logging import configure_logging
from quick_test.openai.demo.client import OpenAIClient
from quick_test.prompts import openai_demo

load_dotenv(settings.REPO_ROOT / ".env")

logger = logging.getLogger(__name__)


def show_banner() -> str:
    print("\n===================================================")
    print("Basic OpenAI Demo\n")
    print("Showcases the following API features:")
    print("  - Sending a single API request to a model")
    print("  - Asking a question about an online image")
    print("  - Asking a question about an online document")
    print("  - Asking a question about an uploaded image file")
    print("  - Using Web Search tool with a model")
    print("  - Using a local function tool with a model")
    print("  - Streaming LLM response")
    print("  - Using Agents SDK in a simple demo")
    print("===================================================\n")

    choice = input("Press Enter to continue or q to quit: ")
    return choice


def simple_query(client: OpenAIClient) -> None:
    logger.info("Sending a single API request to a model...")
    logger.info("Prompt: %s", openai_demo.SIMPLE_PROMPT)
    logger.info("LLM response:")
    client.query(openai_demo.SIMPLE_PROMPT)


def main() -> None:
    logger.info("Starting OpenAI demo.")
    choice = show_banner()
    if choice.lower() == "q":
        logger.info("Exiting OpenAI demo.")
        return

    client = OpenAIClient()
    simple_query(client)


if __name__ == "__main__":
    configure_logging()
    main()
