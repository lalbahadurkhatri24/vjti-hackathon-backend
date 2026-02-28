from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid

class EventBase(BaseModel):
    name: str
    description: Optional[str] = None
    target_persona: Optional[str] = None
    event_date: Optional[datetime] = None

class EventCreate(EventBase):
    pass

class EventUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    target_persona: Optional[str] = None
    event_date: Optional[datetime] = None

class Event(EventBase):
    id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True
