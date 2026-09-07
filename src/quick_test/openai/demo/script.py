from __future__ import annotations

import logging
from pathlib import Path
from time import perf_counter, sleep

from dotenv import load_dotenv

from quick_test.config import settings
from quick_test.config.logging import configure_logging
from quick_test.openai.demo.client import OpenAIClient
from quick_test.prompts import openai_demo

IMAGE_URL = "https://babaksoft-public.s3.eu-west-3.amazonaws.com/image01.jpg"
DOCUMENT_URL = "https://babaksoft-public.s3.eu-west-3.amazonaws.com/document01.pdf"
DOCUMENT_PATH = Path(__file__).resolve().parent / "linkedin.pdf"

load_dotenv(settings.REPO_ROOT / ".env")
logger = logging.getLogger(__name__)


def show_banner() -> str:
    print("\n===================================================")
    print("Basic OpenAI Demo\n")
    print("Showcases the following API features:")
    print("  - Streaming LLM response")
    print("  - Sending a single API request to a model")
    print("  - Asking a question about an online image")
    print("  - Asking a question about an online document")
    print("  - Asking a question about an uploaded document file")
    print("  - Using Web Search tool with a model")
    print("  - Using a local function tool with a model")
    print("===================================================\n")

    choice = input("Press Enter to continue or q to quit: ")
    return choice


def query(client: OpenAIClient) -> None:
    logger.info("Sending a single API request to a model...")
    logger.info("Prompt: %s", openai_demo.QUERY_PROMPT)
    logger.info("LLM response:")
    client.query(openai_demo.QUERY_PROMPT)


def query_image(client: OpenAIClient) -> None:
    logger.info("Asking a question about an online image...")
    logger.info("Question: %s", openai_demo.QUERY_IMAGE_PROMPT)
    logger.info("Image URL: %s", IMAGE_URL)
    logger.info("LLM response:")
    client.query_image(openai_demo.QUERY_IMAGE_PROMPT, IMAGE_URL)


def query_document(client: OpenAIClient) -> None:
    logger.info("Asking a question about an online document...")
    logger.info("Question: %s", openai_demo.QUERY_DOCUMENT_PROMPT)
    logger.info("Document URL: %s", DOCUMENT_URL)
    logger.info("LLM response:")
    client.query_document(openai_demo.QUERY_DOCUMENT_PROMPT, DOCUMENT_URL)


def query_document_file(client: OpenAIClient) -> None:
    logger.info("Asking a question about an uploaded document file...")
    logger.info("Question: %s", openai_demo.QUERY_DOCUMENT_FILE_PROMPT)
    logger.info("Document path: %s", DOCUMENT_PATH)
    logger.info("LLM response:")
    client.query_document_file(
        openai_demo.QUERY_DOCUMENT_FILE_PROMPT, str(DOCUMENT_PATH)
    )


def query_with_search(client: OpenAIClient) -> None:
    logger.info("Using Web Search tool with a model...")
    logger.info("Question: %s", openai_demo.WEB_SEARCH_PROMPT)
    logger.info("LLM response:")
    client.query_with_search(openai_demo.WEB_SEARCH_PROMPT)


def query_with_tools(client: OpenAIClient) -> None:
    writer_name = input("Please enter the name of your favorite writer: ")
    prompt = f"Give me a famous quote by {writer_name}."
    logger.info("Using a local function tool with a model...")
    logger.info("Question: %s", prompt)
    logger.info("LLM response:")
    client.query_with_tools(prompt)


def main() -> None:
    logger.info("Starting OpenAI demo.")
    choice = show_banner()
    if choice.lower() == "q":
        logger.info("Exiting OpenAI demo.")
        return

    start = perf_counter()
    client = OpenAIClient()
    query(client)
    sleep(5.0)
    
    query_image(client)
    sleep(5.0)

    query_document(client)
    sleep(5.0)

    query_document_file(client)
    sleep(5.0)

    query_with_search(client)
    sleep(5.0)

    query_with_tools(client)

    elapsed = perf_counter() - start
    logger.info(f"Elapsed: {elapsed:.3f} seconds.")
    logger.info("OpenAI demo completed.")


if __name__ == "__main__":
    configure_logging()
    main()
