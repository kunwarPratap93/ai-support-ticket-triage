from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime

class TicketCreate(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="Support ticket message")

    @field_validator('message')
    @classmethod
    def message_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Message cannot be empty or just whitespace")
        return v

class TicketResponse(BaseModel):
    id: int
    message: str
    category: str
    priority: str
    keywords: List[str]
    urgency_signals: List[str]
    confidence_score: float
    created_at: datetime

    class Config:
        from_attributes = True
