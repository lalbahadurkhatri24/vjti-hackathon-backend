import os, httpx, asyncio
from dotenv import load_dotenv
load_dotenv()

async def check():
    url = f"{os.getenv('SUPABASE_URL')}/rest/v1/outreach?select=*&limit=1"
    headers = {
        "apikey": os.getenv('SUPABASE_KEY'),
        "Authorization": f"Bearer {os.getenv('SUPABASE_KEY')}"
    }
    async with httpx.AsyncClient() as client:
        res = await client.get(url, headers=headers)
        if res.status_code == 200:
            if res.json():
                print(f"Columns in outreach: {list(res.json()[0].keys())}")
            else:
                print("Table outreach is empty, checking with empty select.")
                url2 = f"{os.getenv('SUPABASE_URL')}/rest/v1/outreach?select=*"
                res2 = await client.get(url2, headers=headers)
                print(f"Res code: {res2.status_code}")
        else:
            print(f"Error checking outreach: {res.status_code}, {res.text}")

if __name__ == '__main__':
    asyncio.run(check())
