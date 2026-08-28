"""Application service for managing in-memory conversation history."""

from typing import Literal

from teacher_assistant.domain.models import ConversationHistory, ConversationTurn


class ConversationService:
    """Manages a bounded, ordered conversation history for one session."""

    def __init__(self, session_id: str, max_turns: int = 20) -> None:
        """Create an empty conversation history for the session."""
        self._history = ConversationHistory(session_id=session_id, max_turns=max_turns)

    def add_turn(self, role: Literal["system", "user", "assistant"], content: str) -> None:
        """Append a new turn and immediately trim if over capacity."""
        self._history.turns.append(ConversationTurn(role=role, content=content))
        self.trim_history()

    def get_messages(self) -> list[dict]:
        """Return all turns as OpenAI-compatible message dicts."""
        return [{"role": t.role, "content": t.content} for t in self._history.turns]

    def trim_history(self) -> None:
        """Remove oldest non-system turns when history exceeds max_turns."""
        if len(self._history.turns) <= self._history.max_turns:
            return
        system = [t for t in self._history.turns if t.role == "system"]
        non_system = [t for t in self._history.turns if t.role != "system"]
        remaining = self._history.max_turns - len(system)
        self._history.turns = system + non_system[-remaining:] if remaining > 0 else system

    def clear(self) -> None:
        """Reset the turn list, preserving session_id and max_turns."""
        self._history.turns = []
