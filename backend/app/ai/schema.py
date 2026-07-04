"""The strict schema every AI-generated question must satisfy.

The same shape is used for both the Azure OpenAI Structured Output contract
and for validating the model's response before it is persisted.
"""

from pydantic import BaseModel, Field

# JSON Schema handed to Azure OpenAI via response_format (json_schema, strict).
QUESTION_JSON_SCHEMA = {
    "name": "leaving_cert_question",
    "strict": True,
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "required": ["question_text", "correct_answer", "solution_steps"],
        "properties": {
            "question_text": {"type": "string"},
            "correct_answer": {"type": "string"},
            "solution_steps": {
                "type": "array",
                "items": {"type": "string"},
            },
        },
    },
}


class GeneratedQuestion(BaseModel):
    """Validated model output. `difficulty`/`source`/`topic` are set
    server-side when persisting — never trusted from the model."""

    question_text: str = Field(min_length=1)
    correct_answer: str = Field(min_length=1)
    solution_steps: list[str] = Field(min_length=1)
