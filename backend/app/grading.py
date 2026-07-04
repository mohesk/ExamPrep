"""Answer grading.

MVP grading is normalised string equality (case/whitespace/trailing-punctuation
insensitive). This is intentionally simple; it can later be upgraded to an
AI-graded comparison without changing the persisted schema.
"""

import re


def _normalise(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"\s+", " ", text)
    return text.rstrip(".")


def is_answer_correct(submitted: str, correct: str) -> bool:
    return _normalise(submitted) == _normalise(correct)
