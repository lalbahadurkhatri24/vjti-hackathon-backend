import os
import time
import imaplib
import email
import httpx
import json
import asyncio
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

# Config
IMAP_SERVER = os.getenv("IMAP_SERVER", "imap.gmail.com")
IMAP_PORT = int(os.getenv("IMAP_PORT", "993"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class ReplyMonitor:
    def __init__(self):
        self.groq_url = "https://api.groq.com/openai/v1/chat/completions"
        self.groq_model = "llama-3.3-70b-versatile"

    async def analyze_reply_sentiment(self, text: str) -> str:
        """Uses Groq to check if a reply is 'Positive' or 'Interested'."""
        prompt = f"""
        Analyze the following email reply from a lead. 
        Categorize it into one of these: "Interested", "Not Interested", "Meeting Requested", or "Neutral".
        
        Reply:
        {text[:2000]}
        
        Return ONLY the category name. No quotes, no explanation.
        """
        headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
        payload = {
            "model": self.groq_model,
            "messages": [{"role": "user", "content": prompt}]
        }
        try:
            async with httpx.AsyncClient() as client:
                res = await client.post(self.groq_url, headers=headers, json=payload, timeout=20.0)
                sentiment = res.json()['choices'][0]['message']['content'].strip()
                # Normalize result
                sentiment = sentiment.replace('"', '').replace('.', '').strip()
                allowed = ["Interested", "Not Interested", "Meeting Requested", "Neutral"]
                if sentiment in allowed:
                    return sentiment
                return "Replied"
        except Exception as e:
            print(f"Sentiment Error: {e}")
            return "Replied"

    async def update_supabase_reply(self, email_addr: str, reply_text: str, sentiment: str):
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }
        
        email_addr = email_addr.strip().lower()

        try:
            async with httpx.AsyncClient() as client:
                # 1. Find lead_id
                check_url = f"{SUPABASE_URL}/rest/v1/leads?email=eq.{email_addr}&select=id"
                response = await client.get(check_url, headers=headers)
                response.raise_for_status()
                existing_leads = response.json()

                if not existing_leads:
                    print(f"DEBUG: No lead found in DB for email '{email_addr}'. Check if it exists in 'leads' table.")
                    return

                lead_id = existing_leads[0]['id']
                print(f"DEBUG: Found lead_id {lead_id} for email {email_addr}")

                # 2. Update lead status and redundant columns for UI visibility
                print(f"DEBUG: Updating lead status to {sentiment}...")
                patch_res = await client.patch(f"{SUPABASE_URL}/rest/v1/leads?id=eq.{lead_id}", 
                                   headers=headers, 
                                   json={
                                       "status": sentiment,
                                       "latest_reply": reply_text,
                                       "sentiment": sentiment
                                   })
                print(f"DEBUG: Lead Patch Status: {patch_res.status_code}")

                # 3. Insert reply into outreach table
                print(f"DEBUG: Inserting reply record into outreach table...")
                outreach_payload = {
                    "lead_id": lead_id,
                    "type": "reply",
                    "content": reply_text,
                    "status": "received",
                    "sent_at": datetime.now(timezone.utc).isoformat()
                }
                outreach_url = f"{SUPABASE_URL}/rest/v1/outreach"
                post_res = await client.post(outreach_url, headers=headers, json=outreach_payload)
                print(f"DEBUG: Outreach Post Status: {post_res.status_code}")
                
                print(f"Logged reply for {email_addr} to outreach table.")

        except Exception as e:
            print(f"Error updating Supabase: {e}")

    def check_emails(self):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Checking for replies to {SENDER_EMAIL}...")
        
        # Load processed IDs to avoid duplicates
        processed_ids = set()
        if os.path.exists("processed_msg_ids.txt"):
            with open("processed_msg_ids.txt", "r") as f:
                processed_ids = set(line.strip() for line in f if line.strip())

        try:
            mail = imaplib.IMAP4_SSL(IMAP_SERVER)
            mail.login(SENDER_EMAIL, SENDER_PASSWORD)
            mail.select("inbox")

            # Search for ALL emails received in the last 7 days to ensure we don't miss any
            # Format: (SINCE "DD-Mon-YYYY")
            from datetime import timedelta
            from_date = (datetime.now() - timedelta(days=7)).strftime("%d-%b-%Y")
            status, messages = mail.search(None, f'(SINCE "{from_date}")')
            
            if status != "OK": 
                print("Search failed.")
                return

            msg_nums = messages[0].split()
            print(f"Found {len(msg_nums)} recent emails. Processing new ones...")

            for num in msg_nums:
                status, data = mail.fetch(num, '(RFC822)')
                if status != "OK": continue

                msg = email.message_from_bytes(data[0][1])
                msg_id = msg.get('Message-ID', f"no-id-{num}")
                
                if msg_id in processed_ids:
                    continue

                from_addr = email.utils.parseaddr(msg['From'])[1].lower().strip()
                
                # Only process if it's from someone we contacted
                # The update_supabase_reply function handles checking if the lead exists
                
                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            body = part.get_payload(decode=True).decode(errors='ignore')
                            break
                else:
                    body = msg.get_payload(decode=True).decode(errors='ignore')

                if not body.strip():
                    continue

                print(f"New reply detected from: {from_addr}")
                
                # Analyze and Sync
                sentiment = asyncio.run(self.analyze_reply_sentiment(body))
                asyncio.run(self.update_supabase_reply(from_addr, body, sentiment))
                
                # Mark as processed
                processed_ids.add(msg_id)
                with open("processed_msg_ids.txt", "a") as f:
                    f.write(f"{msg_id}\n")
                
                print(f"✅ Sync complete for {from_addr} (Status: {sentiment})")

            mail.close()
            mail.logout()
        except Exception as e:
            print(f"IMAP Error: {e}")

if __name__ == "__main__":
    monitor = ReplyMonitor()
    while True:
        monitor.check_emails()
        print("Sleeping for 60s...")
        time.sleep(60)
