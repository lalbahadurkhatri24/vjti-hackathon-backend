import uuid
from app.services.linkedin_service import linkedin_service
from app.services.serper_service import serper_service
from app.services.groq_service import groq_service
from app.services.db_service import db_service
from app.models.lead import LeadCreate, LeadStatus
from app.models.event import Event

class DiscoveryService:
    async def trigger_discovery_for_event(self, event_id: uuid.UUID) -> int:
        """
        Triggers the discovery process for an event and returns the number of leads found.
        """
        event = db_service.get_event(event_id)
        if not event:
            raise ValueError(f"Event with id {event_id} not found")

        # 1. Generate search parameters with Groq
        # We want queries that target LinkedIn specifically
        params = groq_service.generate_search_params(
            event.name, 
            event.description or "", 
            event.target_persona or ""
        )
        
        leads_found_count = 0
        
        # 2. Extract LinkedIn Search Queries from Groq parameters
        # If Groq didn't provide specific site:linkedin.com queries, we can prepend it
        queries = params.get("google_queries", [])
        linkedin_queries = [f"site:linkedin.com/in/ {q}" for q in queries[:3]] # limit to 3 for safety

        profile_urls = []
        for query in linkedin_queries:
            results = await serper_service.search_leads(query)
            for res in results:
                url = res.get("link")
                if url and "linkedin.com/in/" in url:
                    profile_urls.append(url)
        
        # Deduplicate URLs
        profile_urls = list(set(profile_urls))[:5] # limit to 5 leads for now to avoid ban
        print(f"Found {len(profile_urls)} potential LinkedIn profiles.")

        # 3. Scrape Profiles
        for url in profile_urls:
            try:
                # Scrape profile details
                profile_data = await linkedin_service.scrape_profile(url)
                if not profile_data:
                    continue
                
                lead_create = LeadCreate(
                    event_id=event_id,
                    name=profile_data.get("name"),
                    email=None, # LinkedIn scraping doesn't always provide email
                    linkedin_url=url,
                    company=profile_data.get("company"),
                    role=profile_data.get("role"),
                    industry=profile_data.get("industry"),
                    location=profile_data.get("location"),
                    description=profile_data.get("description"),
                    status=LeadStatus.NEW
                )
                
                # Save lead
                db_service.create_lead(lead_create)
                leads_found_count += 1
            except Exception as e:
                print(f"Failed to process lead from {url}: {e}")

        return leads_found_count

discovery_service = DiscoveryService()
