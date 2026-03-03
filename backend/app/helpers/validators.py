import re


def sanitize_topic(topic: str) -> str:
    """Strip excess whitespace and basic HTML/script tags from user topic input."""
    topic = topic.strip()
    topic = re.sub(r"<[^>]+>", "", topic)
    return topic
