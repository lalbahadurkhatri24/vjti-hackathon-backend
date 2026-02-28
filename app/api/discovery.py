from fastapi import APIRouter, HTTPException, Depends
import uuid
from app.services.discovery_service import discovery_service
from pydantic import BaseModel

router = APIRouter(prefix="/discovery", tags=["discovery"])

class DiscoveryTrigger(BaseModel):
    event_id: uuid.UUID

class DiscoveryResponse(BaseModel):
    event_id: uuid.UUID
    leads_found: int
    message: str

@router.post("/trigger", response_model=DiscoveryResponse)
async def trigger_discovery(trigger: DiscoveryTrigger):
    """
    Trigger the lead discovery process for a specific event.
    """
    try:
        leads_count = await discovery_service.trigger_discovery_for_event(trigger.event_id)
        return DiscoveryResponse(
            event_id=trigger.event_id,
            leads_found=leads_count,
            message=f"Discovery completed. Found {leads_count} leads."
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Discovery failed: {str(e)}")
