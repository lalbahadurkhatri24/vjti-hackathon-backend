from pydantic import BaseModel, HttpUrl, EmailStr
from typing import Optional
from datetime import datetime
import uuid
from enum import Enum

class LeadStatus(str, Enum):
    NEW = "new"
    PROCESSED = "processed"
    OUTREACH_PENDING = "outreach_pending"
    CONTACTED = "contacted"
    REPLIED = "replied"
    INTERESTED = "interested"
    NOT_INTERESTED = "not_interested"

class LeadBase(BaseModel):
    event_id: uuid.UUID
    name: str
    email: Optional[EmailStr] = None
    linkedin_url: Optional[str] = None
    company: Optional[str] = None
    role: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None

class LeadCreate(LeadBase):
    status: LeadStatus = LeadStatus.NEW

class LeadUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    linkedin_url: Optional[str] = None
    company: Optional[str] = None
    role: Optional[str] = None
    status: Optional[LeadStatus] = None

class Lead(LeadBase):
    id: uuid.UUID
    status: LeadStatus
    created_at: datetime

    class Config:
        from_attributes = True
