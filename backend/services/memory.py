def build_memory_summary(payload_memory: dict | None, denomination: str, question: str) -> dict:
    memory = payload_memory or {}
    topics = list(memory.get("recent_questions", []))[-4:]
    topics.append(question)
    return {
        "preferred_denomination": denomination,
        "preferred_translation": memory.get("preferred_translation", "WEB"),
        "recent_questions": topics[-5:],
        "previous_topic": topics[-2] if len(topics) > 1 else question,
    }
