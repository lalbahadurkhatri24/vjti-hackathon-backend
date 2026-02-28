import os
import httpx
import asyncio
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

async def test_write():
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }
    
    payload = {
        "email": "test_db_check@example.com",
        "name": "DB Tester",
        "status": "Test"
    }
    
    url = f"{SUPABASE_URL}/rest/v1/outreach"
    print(f"Testing write to 'outreach' table at {url}...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload)
            if response.status_code in [201, 200, 204]:
                print("✅ Write Test SUCCESSFUL!")
                # Cleanup
                await client.delete(f"{url}?email=eq.test_db_check@example.com", headers=headers)
                print("✅ Cleanup SUCCESSFUL!")
            else:
                print(f"❌ Write Test FAILED: {response.status_code}")
                print(f"Details: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_write())
