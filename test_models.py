import uuid
from datetime import datetime
from app.models.event import EventCreate, Event
from app.models.lead import LeadCreate, LeadStatus
from app.models.outreach import OutreachCreate, OutreachType, OutreachStatus

def test_models():
    print("Testing Pydantic Models...")
    
    # Test Event Model
    event_data = {
        "name": "Tech Conference 2024",
        "description": "A big tech event",
        "target_persona": "Software Engineers",
        "event_date": datetime.now()
    }
    event_create = EventCreate(**event_data)
    print(f"EventCreate valid: {event_create.name}")
    
    # Test Lead Model
    lead_data = {
        "event_id": uuid.uuid4(),
        "name": "Jane Doe",
        "email": "jane@example.com",
        "company": "Tech Corp",
        "role": "CTO",
        "status": LeadStatus.NEW
    }
    lead_create = LeadCreate(**lead_data)
    print(f"LeadCreate valid: {lead_create.name}")
    
    # Test Outreach Model
    outreach_data = {
        "lead_id": uuid.uuid4(),
        "type": OutreachType.EMAIL,
        "content": "Hello Jane, would you like to attend...",
        "status": OutreachStatus.DRAFT
    }
    outreach_create = OutreachCreate(**outreach_data)
    print(f"OutreachCreate valid: {outreach_create.type}")
    
    print("All models validated successfully!")

if __name__ == "__main__":
    test_models()
