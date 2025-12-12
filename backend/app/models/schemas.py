from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class PolicyRecord(BaseModel):
    policy_id: str
    client_name: str
    expiry_date: str
    premium: float
    status: str
    carrier: str
    policy_type: str
    priority_score: Optional[float] = None
    source: str = "CRM"

class EmailRecord(BaseModel):
    email_id: str
    subject: str
    date: str
    from_address: str
    to_address: str
    body_snippet: str
    policy_id: Optional[str] = None
    source: str = "Email"

class CalendarEvent(BaseModel):
    event_id: str
    title: str
    date: str
    attendees: List[str]
    notes: Optional[str] = None
    policy_id: Optional[str] = None
    source: str = "Calendar"

class Brief(BaseModel):
    policy_id: str
    client_name: str
    policy_details: dict
    recent_communications: List[dict]
    upcoming_meetings: List[dict]
    recommended_actions: List[str]
    sources: List[dict]
    generated_at: str

class QARequest(BaseModel):
    question: str

class QAResponse(BaseModel):
    question: str
    answer: str
    confidence: float
    sources: List[dict]
    timestamp: str
