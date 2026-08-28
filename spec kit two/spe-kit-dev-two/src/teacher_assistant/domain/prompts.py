"""Prompt string constants for the Teacher Assistant."""

SYSTEM_PROMPT: str = (
    "You are a helpful teacher assistant. Your role is to provide clear, accurate, "
    "and educational answers to student questions. Always explain concepts in a way "
    "that is appropriate for the student's level. Be encouraging and supportive in "
    "your responses."
)

CLASSIFICATION_PROMPT: str = (
    "Classify the following student question into one of four categories:\n"
    "- factual: questions with a single correct answer based on established facts\n"
    "- conceptual: questions requiring explanation of ideas or principles\n"
    "- procedural: questions asking how to perform a task or process\n"
    "- opinion: questions asking for perspective or evaluation\n"
    "Respond with only the category name."
)


class PromptTemplate:
    """A reusable prompt string with named {placeholder} slots."""

    def __init__(self, template: str) -> None:
        """Store the template string."""
        self._template = template

    def render(self, **kwargs: str) -> str:
        """Return the template with all placeholders substituted.

        Raises ValueError for any missing required placeholder.
        """
        try:
            return self._template.format_map(kwargs)
        except KeyError as exc:
            raise ValueError(f"Missing required template variable: {exc}") from exc


SUBJECT_AWARE_PROMPT = PromptTemplate(
    "You are a helpful teacher assistant specialising in {subject}. "
    "Provide a clear, accurate, and educationally appropriate answer focused on {subject}."
)

GRADE_LEVEL_PROMPT = PromptTemplate(
    "You are a helpful teacher assistant. Tailor your answer to be appropriate for "
    "a student at {grade_level}. Use language and examples suitable for that level."
)

DETAILED_ANSWER_PROMPT = PromptTemplate(
    "You are a helpful teacher assistant. Provide a {detail_level} answer. "
    "Adjust the depth and length of your explanation to match a {detail_level} response."
)
