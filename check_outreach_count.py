import os, httpx, asyncio
from dotenv import load_dotenv
load_dotenv()

async def check():
    url = f"{os.getenv('SUPABASE_URL')}/rest/v1/outreach"
    headers = {
        "apikey": os.getenv('SUPABASE_KEY'),
        "Authorization": f"Bearer {os.getenv('SUPABASE_KEY')}",
        "Prefer": "count=exact"
    }
    async with httpx.AsyncClient() as client:
        res = await client.head(url, headers=headers)
        if res.status_code in [200, 206]:
            print(f"Outreach records: {res.headers.get('Content-Range')}")
        else:
            print(f"Error checking outreach count: {res.status_code}, {res.text}")

if __name__ == '__main__':
    asyncio.run(check())
