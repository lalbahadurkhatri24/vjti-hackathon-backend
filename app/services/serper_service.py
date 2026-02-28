import httpx
from app.core.config import settings
from typing import List, Dict, Any

class SerperService:
    def __init__(self):
        self.api_key = settings.SERPER_API_KEY
        self.url = "https://google.serper.dev/search"

    async def search_leads(self, query: str) -> List[Dict[str, Any]]:
        """
        Searches for potential leads using Serper (Google Search API).
        """
        if not self.api_key:
            print("Warning: SERPER_API_KEY is not set")
            return []

        payload = {
            "q": query,
            "num": 10
        }
        headers = {
            'X-API-KEY': self.api_key,
            'Content-Type': 'application/json'
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(self.url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                
                # Extract relevant info from organic results
                results = []
                for result in data.get("organic", []):
                    results.append({
                        "title": result.get("title"),
                        "link": result.get("link"),
                        "snippet": result.get("snippet")
                    })
                return results
            except Exception as e:
                print(f"Serper search failed: {e}")
                return []

serper_service = SerperService()
