from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str
    denomination: str = "Neutral"
    memory: dict = Field(default_factory=dict)


class RetrievedChunk(BaseModel):
    id: str
    title: str
    source: str
    text: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    citations: list[str]
    retrieved_context: list[RetrievedChunk]
    badges: list[str]
    safety_status: str
    moderation_triggered: bool
    image_prompt: dict | None = None
    memory: dict


class ReferenceValidationResponse(BaseModel):
    valid: bool
    reason: str
    reference: str | None = None
