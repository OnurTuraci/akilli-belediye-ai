from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ComplaintCreate(BaseModel):
    text: str


class StatusUpdate(BaseModel):
    status: str


class ComplaintResponse(BaseModel):
    id: int
    title: str
    description: str
    location: str

    category: Optional[str]
    department: Optional[str]
    priority: Optional[str]
    risk_score: Optional[int]
    estimated_solution_time: Optional[str]

    ai_summary: Optional[str]
    recommended_action: Optional[str]

    image_url: Optional[str]

    assigned_team: Optional[str]
    estimated_cost: Optional[str]

    spam_score: Optional[int]
    trust_score: Optional[int]
    is_possible_spam: Optional[int]

    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class ChatbotRequest(BaseModel):
    question: str        