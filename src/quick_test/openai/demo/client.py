import logging
from time import sleep

from openai import OpenAI

from quick_test.config import settings

logger = logging.getLogger(__name__)


class OpenAIClient:
    def __init__(self):
        """Initialize utility OpenAI client with configured model."""

        self._client = OpenAI()
        logger.info(f"Initialized OpenAI client with model: {settings.LLM_MODEL}")

    def query(self, prompt: str) -> None:
        stream = self._client.responses.create(
            model=settings.LLM_MODEL,
            input=prompt,
            stream=True,
        )

        for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)
                sleep(0.1)  # Add a small delay to simulate a typewriter effect

        print("\n")
