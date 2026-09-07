import json
import logging
from pathlib import Path
from time import sleep
from typing import Any

from openai import OpenAI

from quick_test.config import settings
from quick_test.openai.demo.quotes import FAMOUS_QUOTES
from quick_test.prompts.openai_demo import FUNCTION_TOOL_PROMPT

logger = logging.getLogger(__name__)


def quote_from(writer_name: str) -> str:
    """
    Get a famous quote from a given writer.

    Args:
        writer_name:
            Name of the writer whose quote is requested.

    Returns:
        A famous quote from the given writer.
    """

    if not writer_name or not writer_name.split():
        raise ValueError("Invalid writer name")

    logger.info("Getting famous quote by: %s", writer_name)
    if writer_name in FAMOUS_QUOTES:
        return FAMOUS_QUOTES[writer_name]

    logger.info(
        "Writer not found in built-in dataset. asking '%s' for a famous quote.",
        settings.LLM_MODEL,
    )

    client = OpenAI()
    prompt = FUNCTION_TOOL_PROMPT.format(writer_name=writer_name)
    response = client.responses.create(
        model=settings.LLM_MODEL,
        input=prompt,
    )

    return response.output_text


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
                sleep(0.05)  # Add a small delay to simulate a typewriter effect

        print("\n")

    def query_image(self, prompt: str, image_url: str) -> None:
        stream = self._client.responses.create(
            model=settings.LLM_MODEL,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": prompt,
                        },
                        {
                            "type": "input_image",
                            "image_url": image_url,
                        },
                    ],
                }
            ],
            stream=True,
        )

        for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)
                sleep(0.05)

        print("\n")

    def query_document(self, prompt: str, document_url: str) -> None:
        stream = self._client.responses.create(
            model=settings.LLM_MODEL,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": prompt,
                        },
                        {
                            "type": "input_file",
                            "file_url": document_url,
                        },
                    ],
                }
            ],
            stream=True,
        )

        for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)
                sleep(0.05)

        print("\n")

    def query_document_file(self, prompt: str, document_path: str) -> None:
        doc_path = Path(document_path).resolve()
        if not doc_path.exists():
            logger.error(f"Document file not found: {document_path}")
            return

        with open(doc_path, "rb") as doc_file:
            file = self._client.files.create(file=doc_file, purpose="user_data")

            stream = self._client.responses.create(
                model=settings.LLM_MODEL,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_file",
                                "file_id": file.id,
                            },
                            {
                                "type": "input_text",
                                "text": prompt,
                            },
                        ],
                    }
                ],
                stream=True,
            )

        for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)
                sleep(0.05)

        print("\n")

    def query_with_search(self, prompt: str) -> None:
        stream = self._client.responses.create(
            model=settings.LLM_MODEL,
            tools=[{"type": "web_search"}],
            input=prompt,
            stream=True,
        )

        for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)
                sleep(0.05)

        print("\n")

    def query_with_tools(self, prompt: str) -> None:
        tools = self._get_tools()
        response = self._client.responses.create(
            model=settings.LLM_MODEL,
            input=prompt,
            tools=tools,
        )

        tool_outputs: list[dict[str, Any]] = []
        for item in response.output:
            if item.type != "function_call":
                continue

            if item.name == "quote_from":
                arguments = json.loads(item.arguments)
                result = quote_from(**arguments)
            else:
                result = f"Unknown tool: {item.name}"

            tool_outputs.append(
                {
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": result,
                }
            )

        if not tool_outputs:
            print(response.output_text)
            return

        stream = self._client.responses.create(
            model=settings.LLM_MODEL,
            previous_response_id=response.id,
            input=tool_outputs,
            tools=tools,
            stream=True,
        )

        for event in stream:
            if event.type == "response.output_text.delta":
                print(event.delta, end="", flush=True)
                sleep(0.05)

        print("\n")

    def _get_tools(self) -> list[dict]:
        return [
            {
                "type": "function",
                "name": "quote_from",
                "description": "Get a famous quote from a given writer.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "writer_name": {
                            "type": "string",
                            "description": "Name of the writer whose quote is requested.",
                        }
                    },
                    "required": ["writer_name"],
                    "additionalProperties": False,
                },
                "strict": True,
            },
        ]
