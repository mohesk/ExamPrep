"""Azure OpenAI access. Called only from the backend; the key never leaves it."""

import json
from functools import lru_cache

from openai import AzureOpenAI

from app.ai.prompts import build_question_prompt
from app.ai.schema import QUESTION_JSON_SCHEMA, GeneratedQuestion
from app.config import get_settings


@lru_cache
def _client() -> AzureOpenAI:
    settings = get_settings()
    if not (settings.azure_openai_endpoint and settings.azure_openai_api_key):
        raise RuntimeError(
            "Azure OpenAI is not configured. Set AZURE_OPENAI_ENDPOINT, "
            "AZURE_OPENAI_API_KEY, and AZURE_OPENAI_DEPLOYMENT."
        )
    return AzureOpenAI(
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
    )


def generate_question(
    subject: str,
    topic: str,
    difficulty: str,
    level: str,
    exam_structure: str = "",
) -> GeneratedQuestion:
    """Generate one question using Azure OpenAI Structured Outputs.

    The strict JSON schema guarantees the shape; we still validate with Pydantic
    before returning so nothing malformed reaches the database.
    """
    settings = get_settings()
    messages = build_question_prompt(
        subject, topic, difficulty, level, exam_structure
    )
    completion = _client().chat.completions.create(
        model=settings.azure_openai_deployment,
        messages=messages,
        response_format={
            "type": "json_schema",
            "json_schema": QUESTION_JSON_SCHEMA,
        },
    )
    raw = completion.choices[0].message.content
    return GeneratedQuestion.model_validate(json.loads(raw))
