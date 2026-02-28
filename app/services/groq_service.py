from groq import Groq
from app.core.config import settings
from typing import List, Dict, Any
import json

class GroqService:
    def __init__(self):
        if settings.GROQ_API_KEY:
            self.client = Groq(api_key=settings.GROQ_API_KEY)
            self.model_id = 'llama-3.1-8b-instant'
        else:
            self.client = None
            self.model_id = None

    def generate_search_params(self, event_name: str, event_description: str, target_persona: str) -> Dict[str, Any]:
        """
        Generates search parameters for Serper and Apollo based on event details using Groq.
        """
        if not self.client:
            raise ValueError("GROQ_API_KEY is not set")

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

        Return ONLY the JSON object. No extra text.
        """
        
        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model=self.model_id,
                response_format={"type": "json_object"}
            )
            return json.loads(chat_completion.choices[0].message.content)
        except Exception as e:
            print(f"Error calling or parsing Groq: {e}")
            return {
                "google_queries": [f"{event_name} {target_persona}"],
                "apollo_filters": {
                    "job_titles": [target_persona],
                    "industries": [],
                    "keywords": [event_name]
                }
            }

groq_service = GroqService()
