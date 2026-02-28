from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid
from enum import Enum

class OutreachType(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    LINKEDIN = "linkedin"

class OutreachStatus(str, Enum):
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    SENT = "sent"
    FAILED = "failed"

class OutreachBase(BaseModel):
    lead_id: uuid.UUID
    type: OutreachType
    content: str

class OutreachCreate(OutreachBase):
    status: OutreachStatus = OutreachStatus.DRAFT

class OutreachUpdate(BaseModel):
    content: Optional[str] = None
    status: Optional[OutreachStatus] = None

class Outreach(OutreachBase):
    id: uuid.UUID
    status: OutreachStatus
    sent_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
