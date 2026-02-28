import os
import httpx
import asyncio
import json
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

async def check_leads_schema():
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}"
    }
    
    # Get one record from leads to see structure
    url = f"{SUPABASE_URL}/rest/v1/leads?limit=1"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                if data:
                    print(f"Columns in 'leads': {json.dumps(list(data[0].keys()), indent=2)}")
                else:
                    print("Table 'leads' is empty, but it exists.")
            else:
                print(f"Error checking leads: {response.status_code}")
                print(response.text)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_leads_schema())
