"""
Simple prompts used in OpenAI demo.
"""

QUERY_PROMPT = "Explain generative AI using 200 tokens max."

QUERY_IMAGE_PROMPT = """
List vector providers in this image that support one or more of the following features:
- GraphQL
- GPU acceleration
- gRPC API
- PostgreSQL
- Serverless"""

QUERY_DOCUMENT_PROMPT = """Use the attached document to answer the following questions:
- What is the key rule in data splitting?
- What are the main strategies for handling missing values?
- Provide a sample code for standardization using scikit-learn."""

QUERY_DOCUMENT_FILE_PROMPT = """Use the attached document and tell me about this candidate's
top skills, strenghts and interests."""

WEB_SEARCH_PROMPT = """What are the latest updates on US-Iran conflict?"""

FUNCTION_TOOL_PROMPT = """
Provide a famous quote by '{writer_name}'. If this person has no recorded famous quotes,
reply with exactly: No quotes found for {writer_name}.
Don't make up any quotes and don't explain your response."""
