"""Reusable prompt construction for question generation."""


def build_question_prompt(
    subject: str,
    topic: str,
    difficulty: str,
    level: str,
    exam_structure: str = "",
) -> list[dict[str, str]]:
    """Build the chat messages for generating one Leaving Cert question.

    Returns a messages list (system + user) suitable for the chat completions
    API. The strict JSON schema is enforced separately via response_format, so
    the prompt only needs to describe intent and quality expectations.
    """
    system = (
        "You are an expert Irish Leaving Certificate examiner and tutor. "
        "You write exam-style questions that match the standard, style, and "
        "difficulty of real Leaving Cert papers. You always return a single "
        "self-contained question, its definitive correct answer, and a clear "
        "step-by-step worked solution a student can learn from."
    )

    lines = [
        f"Write ONE {difficulty} {level}-level Leaving Cert question.",
        f"Subject: {subject}",
        f"Topic: {topic}",
    ]
    if exam_structure.strip():
        lines.append(f"Exam structure context: {exam_structure.strip()}")
    lines += [
        "",
        "Requirements:",
        "- The question must be answerable on its own, with no missing context.",
        "- 'correct_answer' must be the concise definitive answer.",
        "- 'solution_steps' must be an ordered list of clear steps that work "
        "through to the answer; each element is one step.",
        "- Match the tone and rigour of an actual Leaving Cert paper.",
    ]

    return [
        {"role": "system", "content": system},
        {"role": "user", "content": "\n".join(lines)},
    ]
