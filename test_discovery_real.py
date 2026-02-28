import asyncio
import uuid
import json
from unittest.mock import MagicMock, patch
from datetime import datetime
from app.models.event import Event
from app.models.lead import Lead, LeadStatus
from app.services.discovery_service import discovery_service

# Mock Event Data
MOCK_EVENT_ID = uuid.uuid4()
MOCK_EVENT = Event(
    id=MOCK_EVENT_ID,
    name="AI Summit 2024",
    description="A premier conference focused on Generative AI and LLM applications in enterprise.",
    target_persona="VP of Engineering, CTO, AI Founders",
    created_at=datetime.now()
)

async def test_real_discovery():
    print("\n" + "="*50)
    print("🚀 STARTING REAL LINKEDIN DISCOVERY TEST")
    print("="*50)
    print(f"Event: {MOCK_EVENT.name}")
    print(f"Persona: {MOCK_EVENT.target_persona}")
    print("-" * 50)

    # Mock DB Service
    mock_db = MagicMock()
    mock_db.get_event.return_value = MOCK_EVENT
    
    saved_leads = []
    def mock_create_lead(lead_create):
        lead = Lead(
            id=uuid.uuid4(),
            **lead_create.model_dump(),
            created_at=datetime.now()
        )
        saved_leads.append(lead)
        return lead
    
    mock_db.create_lead.side_effect = mock_create_lead

    # Patch ONLY the database service
    with patch('app.services.discovery_service.db_service', mock_db):
        try:
            print("📡 Starting Discovery (Serper -> LinkedIn)...")
            leads_count = await discovery_service.trigger_discovery_for_event(MOCK_EVENT_ID)
            
            print("\n" + "="*50)
            print(f"✅ DISCOVERY COMPLETED: FOUND {leads_count} LEADS")
            print("="*50)
            
            for i, lead in enumerate(saved_leads, 1):
                print(f"\nLead #{i}:")
                print(f"  👤 Name: {lead.name}")
                print(f"  🏢 Company: {lead.company}")
                print(f"  💼 Role: {lead.role}")
                print(f"  🔗 LinkedIn: {lead.linkedin_url}")
                print(f"  📍 Location: {lead.location}")
                print("-" * 30)

        except Exception as e:
            print(f"\n❌ ERROR during discovery: {str(e)}")
            print("Tip: Make sure GROQ_API_KEY, SERPER_API_KEY, LINKEDIN_EMAIL, and LINKEDIN_PASSWORD are set.")
        finally:
            # We should close the browser session if it was opened
            from app.services.linkedin_service import linkedin_service
            await linkedin_service.close()

if __name__ == "__main__":
    asyncio.run(test_real_discovery())
