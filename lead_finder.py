import os
import sys
import json
import argparse
import httpx
import asyncio
from dotenv import load_dotenv
from typing import List, Dict, Any

# Load environment variables from .env file
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

class LeadFinder:
    def __init__(self):
        if not GROQ_API_KEY:
            print("Error: GROQ_API_KEY not found in .env file.")
            sys.exit(1)
        if not SERPER_API_KEY:
            print("Error: SERPER_API_KEY not found in .env file.")
            sys.exit(1)
        
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {GROQ_API_KEY}"
        }
        self.serper_url = "https://google.serper.dev/search"
        self.model = "llama-3.3-70b-versatile"

    async def _call_groq(self, prompt: str, is_json: bool = True) -> Any:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        if is_json:
            payload["response_format"] = {"type": "json_object"}

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                content_text = result['choices'][0]['message']['content']
                
                if is_json:
                    data = json.loads(content_text)
                    # Handle wrapping objects
                    if isinstance(data, dict) and len(data) == 1:
                        val = list(data.values())[0]
                        if isinstance(val, (list, dict)):
                            return val
                    return data
                return content_text
            except Exception as e:
                print(f"Error calling Groq: {e}")
                return None

    async def _search_serper(self, query: str) -> List[Dict[str, Any]]:
        headers = {
            'X-API-KEY': SERPER_API_KEY,
            'Content-Type': 'application/json'
        }
        payload = {"q": query, "num": 5}
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(self.serper_url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("organic", [])
            except Exception as e:
                print(f"Serper search failed: {e}")
                return []

    async def find_leads(self, intent: str) -> List[Dict[str, Any]]:
        print(f"Generating search queries for intent: '{intent}'...")
        query_prompt = f"""
        Based on the user's intent to find leads, generate 3 highly targeted Google Search queries.
        Target professionals on LinkedIn ("site:linkedin.com/in/") and company contact pages.
        
        Intent: {intent}
        
        Return a JSON object with a key "queries" containing a list of strings.
        """
        data = await self._call_groq(query_prompt)
        queries = data if isinstance(data, list) else data.get("queries", [intent]) if isinstance(data, dict) else [intent]
        
        all_results = []
        for query in queries:
            print(f"Searching: {query}...")
            results = await self._search_serper(query)
            all_results.extend(results)
        
        if not all_results:
            return []

        print("Analyzing search results to extract leads...")
        context = "\n".join([f"Title: {r.get('title')}\nSnippet: {r.get('snippet')}\nLink: {r.get('link')}\n---" for r in all_results])
        
        extraction_prompt = f"""
        From the following search results, extract a list of potential leads.
        Each lead should have:
        - name (Person or Company)
        - email (if visible or N/A)
        - company
        - source (link)

        Search Results:
        {context}

        Return a JSON object with a key "leads" containing a list of objects with keys: "name", "email", "company", "source".
        Return ONLY the JSON.
        """
        data = await self._call_groq(extraction_prompt)
        leads = data if isinstance(data, list) else data.get("leads", []) if isinstance(data, dict) else []
        return leads

    def print_table(self, leads: List[Dict[str, str]]):
        if not leads:
            print("\nNo leads found for this intent.")
            return

        headers = ["Name", "Email", "Company", "Source"]
        keys = ["name", "email", "company", "source"]
        
        widths = [len(h) for h in headers]
        for lead in leads:
            for i, key in enumerate(keys):
                val = str(lead.get(key, "N/A"))
                if key == "source" and len(val) > 40:
                    val = val[:37] + "..."
                widths[i] = max(widths[i], len(val))

        separator = "+" + "+".join(["-" * (w + 2) for w in widths]) + "+"
        print("\nFound Leads Table (Groq):")
        print(separator)
        header_row = "|" + "|".join([f" {headers[i].ljust(widths[i])} " for i in range(len(headers))]) + "|"
        print(header_row)
        print(separator)

        for lead in leads:
            vals = []
            for i, key in enumerate(keys):
                val = str(lead.get(key, "N/A"))
                if key == "source" and len(val) > 40:
                    val = val[:37] + "..."
                vals.append(val.ljust(widths[i]))
            row = "|" + "|".join([f" {v} " for v in vals]) + "|"
            print(row)
        print(separator)

async def main():
    parser = argparse.ArgumentParser(description="Find leads using ChatGPT and Serper.")
    parser.add_argument("--intent", type=str, required=False, help="Description of the leads you want to find.")
    args = parser.parse_args()

    intent = args.intent
    if not intent:
        print("\n=== ChatGPT Lead Finder (Discovery Mode) ===")
        print("What kind of leads are you looking for today?")
        intent = input("Describe your intent: ").strip()
        
        if not intent:
            print("No intent provided. Exiting.")
            return

    finder = LeadFinder()
    leads = await finder.find_leads(intent)
    finder.print_table(leads)

if __name__ == "__main__":
    asyncio.run(main())
