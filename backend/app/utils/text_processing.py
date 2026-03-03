def truncate(text: str, max_length: int = 500) -> str:
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def build_transcript_text(exchanges: list[dict]) -> str:
    """Flatten Q&A pairs into a readable transcript string for LLM context."""
    lines: list[str] = []
    for i, ex in enumerate(exchanges, 1):
        lines.append(f"Q{i}: {ex['question']}")
        if ex.get("answer"):
            lines.append(f"A{i}: {ex['answer']}")
    return "\n".join(lines)
