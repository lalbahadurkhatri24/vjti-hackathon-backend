from typing import List, Optional
import uuid
from app.db.supabase import supabase
from app.models.event import Event, EventCreate, EventUpdate
from app.models.lead import Lead, LeadCreate, LeadUpdate
from app.models.outreach import Outreach, OutreachCreate, OutreachUpdate

class DBService:
    @staticmethod
    def create_event(event: EventCreate) -> Event:
        response = supabase.table("events").insert(event.model_dump()).execute()
        return Event(**response.data[0])

    @staticmethod
    def get_event(event_id: uuid.UUID) -> Optional[Event]:
        response = supabase.table("events").select("*").eq("id", str(event_id)).execute()
        if not response.data:
            return None
        return Event(**response.data[0])

    @staticmethod
    def get_all_events() -> List[Event]:
        response = supabase.table("events").select("*").execute()
        return [Event(**item) for item in response.data]

    @staticmethod
    def create_lead(lead: LeadCreate) -> Lead:
        response = supabase.table("leads").insert(lead.model_dump()).execute()
        return Lead(**response.data[0])

    @staticmethod
    def get_leads_for_event(event_id: uuid.UUID) -> List[Lead]:
        response = supabase.table("leads").select("*").eq("event_id", str(event_id)).execute()
        return [Lead(**item) for item in response.data]

    @staticmethod
    def update_lead(lead_id: uuid.UUID, lead_update: LeadUpdate) -> Lead:
        response = supabase.table("leads").update(lead_update.model_dump(exclude_unset=True)).eq("id", str(lead_id)).execute()
        return Lead(**response.data[0])

    @staticmethod
    def create_outreach(outreach: OutreachCreate) -> Outreach:
        response = supabase.table("outreach").insert(outreach.model_dump()).execute()
        return Outreach(**response.data[0])

    @staticmethod
    def get_outreach_for_lead(lead_id: uuid.UUID) -> List[Outreach]:
        response = supabase.table("outreach").select("*").eq("lead_id", str(lead_id)).execute()
        return [Outreach(**item) for item in response.data]

db_service = DBService()
