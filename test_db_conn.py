import os
import httpx
import asyncio
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

async def test_db():
    print(f"Testing connection to: {SUPABASE_URL}")
    
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json"
    }
    
    # Try outreach_leads first
    for table in ["outreach_leads", "outreach"]:
        print(f"Checking table: {table}...")
        url = f"{SUPABASE_URL}/rest/v1/{table}?select=count"
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=headers)
                if response.status_code == 200:
                    print(f"✅ Found table: {table}")
                    return
                elif response.status_code == 404:
                    print(f"⚠️ Table '{table}' not found.")
                else:
                    print(f"❌ Error {response.status_code}: {response.text}")
        except Exception as e:
            print(f"❌ Connection failed for {table}: {e}")

    print("\n[IMPORTANT] It seems the required tables are missing.")
    print("Please run the SQL code in 'backend/schema.sql' in your Supabase SQL Editor.")

if __name__ == "__main__":
    asyncio.run(test_db())
