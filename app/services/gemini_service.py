from google import genai
from app.core.config import settings
from typing import List, Dict, Any
import json

class GeminiService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
            self.model_id = 'gemini-1.5-flash' # More reliable for free tier
        else:
            self.client = None
            self.model_id = None

    def generate_search_params(self, event_name: str, event_description: str, target_persona: str) -> Dict[str, Any]:
        """
        Generates search parameters for Serper and Apollo based on event details.
        """
        if not self.client:
            raise ValueError("GEMINI_API_KEY is not set")

        prompt = f"""
        Given the following event details and target persona, generate:
        1. A list of 5-8 search queries for Google Search (to find companies/leads).
        2. A set of filters for a lead database like Apollo (job titles, industries, keywords).

        Event Name: {event_name}
        Event Description: {event_description}
        Target Persona: {target_persona}

        Return the response as a JSON object with the following structure:
        {{
            "google_queries": ["query1", "query2", ...],
            "apollo_filters": {{
                "job_titles": ["title1", "title2", ...],
                "industries": ["industry1", ...],
                "keywords": ["keyword1", ...]
            }}
        }}
        """
        
        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config={
                    'response_mime_type': 'application/json'
                }
            )
            # The new SDK handles JSON response_mime_type which simplifies parsing
            return json.loads(response.text)
        except Exception as e:
            print(f"Error calling or parsing Gemini: {e}")
            return {
                "google_queries": [f"{event_name} {target_persona}"],
                "apollo_filters": {
                    "job_titles": [target_persona],
                    "industries": [],
                    "keywords": [event_name]
                }
            }

gemini_service = GeminiService()
