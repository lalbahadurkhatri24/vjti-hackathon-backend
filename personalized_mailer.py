import os
import sys
import json
import argparse
import httpx
# import pandas as pd  # Removed from top-level
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime, timezone
from dotenv import load_dotenv
from typing import List, Dict, Any

# Load environment variables
load_dotenv()

# API and SMTP Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

class PersonalizedMailer:
    def __init__(self):
        if not GROQ_API_KEY:
            print("Error: GROQ_API_KEY not found in .env file.")
            sys.exit(1)
        
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {GROQ_API_KEY}"
        }
        self.model = "llama-3.3-70b-versatile"

    async def generate_email_body(self, lead_data: Dict[str, Any], instructions: str) -> str:
        """
        Uses Groq to generate a personalized email body based on lead data and user instructions.
        """
        lead_info = ", ".join([f"{k}: {v}" for k, v in lead_data.items()])
        prompt = f"""
        {instructions}

        LEAD INFORMATION:
        {lead_info}

        INSTRUCTIONS:
        1. Use the lead information above to personalize the email.
        2. Return ONLY the email body text. 
        3. Do not include subject lines, "Dear [Name]", or any meta-text. 
        4. Focus on the content of the message.
        """

        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                return result['choices'][0]['message']['content'].strip()
        except Exception as e:
            print(f"Error generating email for {lead_data.get('email', 'unknown')}: {e}")
            return f"Hi {lead_data.get('name', 'there')},\n\nWe would love to connect with you regarding {context}."

    async def parse_leads_from_text(self, text: str) -> List[Dict[str, Any]]:
        """
        Uses Groq to extract a list of leads (name, email, company, role) from raw text.
        """
        prompt = f"""
        Extract a list of potential leads from the following text. 
        For each lead, identify their:
        - name
        - email
        - company
        - role

        Text:
        {text[:8000]} # Limit text length for API

        Return a JSON array of objects with keys: "name", "email", "company", "role".
        If a piece of information is missing, use "N/A".
        Return ONLY the JSON.
        """

        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self.api_url, headers=self.headers, json=payload, timeout=30.0)
                response.raise_for_status()
                result = response.json()
                content = result['choices'][0]['message']['content']
                data = json.loads(content)
                if isinstance(data, dict):
                    for val in data.values():
                        if isinstance(val, list): return val
                return data if isinstance(data, list) else []
        except Exception as e:
            print(f"Error parsing leads from text: {e}")
            return []

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        try:
            from pypdf import PdfReader
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""

    def extract_text_from_url(self, url: str) -> str:
        try:
            import requests
            from bs4 import BeautifulSoup
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            # Remove scripts and styles
            for script in soup(["script", "style"]):
                script.extract()
            return soup.get_text(separator=' ')
        except Exception as e:
            print(f"Error scraping URL: {e}")
            return ""

    def transform_google_sheets_url(self, url: str) -> str:
        """
        Converts a standard Google Sheets 'edit' link into a direct CSV export link.
        """
        if "docs.google.com/spreadsheets" in url and "/edit" in url:
            base_url = url.split("/edit")[0]
            return f"{base_url}/export?format=csv"
        return url

    async def log_lead_to_supabase(self, lead_data: Dict[str, Any], body: str, status: str = "sent"):
        """
        Logs or updates a lead's status in Supabase using the 'leads' and 'outreach' tables.
        """
        if not SUPABASE_URL or not SUPABASE_KEY:
            return None

        email = lead_data.get('email') or lead_data.get('Email') or lead_data.get('EMAIL')
        if not email: return None
        
        email = str(email).strip().lower().replace('[', '').replace(']', '').replace("'", "").replace('"', '')
        
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }

        try:
            async with httpx.AsyncClient() as client:
                # 1. Check if lead exists
                check_url = f"{SUPABASE_URL}/rest/v1/leads?email=eq.{email}&select=id"
                response = await client.get(check_url, headers=headers)
                response.raise_for_status()
                existing_leads = response.json()

                lead_id = None
                if existing_leads:
                    lead_id = existing_leads[0]['id']
                else:
                    # 2. Create lead if missing
                    lead_payload = {
                        "email": email,
                        "name": lead_data.get('name') or lead_data.get('Name') or "N/A",
                        "company": lead_data.get('company') or lead_data.get('Company') or "N/A",
                        "role": lead_data.get('role') or lead_data.get('Role') or "N/A",
                        "status": "Targeted"
                    }
                    create_url = f"{SUPABASE_URL}/rest/v1/leads"
                    create_res = await client.post(create_url, headers=headers, json=lead_payload)
                    create_res.raise_for_status()
                    created_data = create_res.json()
                    if created_data:
                        lead_id = created_data[0]['id']

                if not lead_id:
                    print(f"Could not find or create lead for {email}")
                    return None

                # 3. Log to outreach table
                outreach_payload = {
                    "lead_id": lead_id,
                    "type": "email",
                    "content": body,
                    "status": status,
                    "sent_at": datetime.now(timezone.utc).isoformat()
                }
                outreach_url = f"{SUPABASE_URL}/rest/v1/outreach"
                outreach_res = await client.post(outreach_url, headers=headers, json=outreach_payload)
                outreach_res.raise_for_status()
                
                # Also update lead status to active if we sent an email
                if status == "sent":
                    await client.patch(f"{SUPABASE_URL}/rest/v1/leads?id=eq.{lead_id}", 
                                       headers=headers, 
                                       json={"status": "Outreach Sent"})
                elif status == "discovered":
                    await client.patch(f"{SUPABASE_URL}/rest/v1/leads?id=eq.{lead_id}", 
                                       headers=headers, 
                                       json={"status": "Targeted"})
                
                return lead_id

        except Exception as e:
            print(f"Error logging to Supabase: {e}")
            return None

    async def generate_follow_up(self, lead_data: Dict[str, Any], incoming_reply: str) -> str:
        """
        Generates a professional follow-up email based on the lead's reply.
        """
        prompt = f"""
        You are an AI assistant for VJTI Hackathon. 
        Draft a professional, helpful, and positive follow-up email to the following lead who responded to our initial outreach.
        
        Lead Name: {lead_data.get('name', 'there')}
        Lead Company: {lead_data.get('company', 'N/A')}
        Lead Role: {lead_data.get('role', 'N/A')}
        
        Their Reply:
        "{incoming_reply}"
        
        Goal: 
        1. Acknowledge their message warmly.
        2. Provide value based on their response (e.g., if interested, suggest a next step or demo).
        3. Keep it concise and human-like.
        4. Do NOT use placeholders like [Your Name]. Sign off as "The VJTI Team".
        
        Return ONLY the email body.
        """
        
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}]
        }
        
        try:
            async with httpx.AsyncClient() as client:
                res = await client.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=30.0)
                res.raise_for_status()
                return res.json()['choices'][0]['message']['content'].strip()
        except Exception as e:
            print(f"Error generating follow-up: {e}")
            return "Thank you for your response! We'd love to discuss this further. When are you free for a quick chat?"

    def send_email(self, to_email: str, subject: str, body: str, attachment_path: str = None):
        """
        Sends an email via SMTP with optional attachment.
        """
        if not SENDER_EMAIL or not SENDER_PASSWORD:
            print("Error: SMTP credentials (SENDER_EMAIL, SENDER_PASSWORD) not found in .env.")
            return False

        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        if attachment_path and os.path.exists(attachment_path):
            try:
                with open(attachment_path, "rb") as attachment:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(attachment.read())
                    encoders.encode_base64(part)
                    part.add_header(
                        "Content-Disposition",
                        f"attachment; filename= {os.path.basename(attachment_path)}",
                    )
                    msg.attach(part)
            except Exception as e:
                print(f"Failed to attach file: {e}")

        try:
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Failed to send email to {to_email}: {e}")
            return False

async def main():
    parser = argparse.ArgumentParser(description="Send personalized emails using Groq and SMTP.")
    parser.add_argument("--file", required=True, help="Path to CSV, PDF, or a URL.")
    parser.add_argument("--context", help="Drafting instructions (optional, will ask if missing).")
    parser.add_argument("--subject", default="Invitation from VJTI", help="Email subject line.")
    parser.add_argument("--attachment", help="Path to a file to attach to all emails.")
    args = parser.parse_args()

    # Load data
    leads = []
    mailer = PersonalizedMailer()

    try:
        if args.file.startswith(('http://', 'https://')):
            url = mailer.transform_google_sheets_url(args.file)
            print(f"Fetching leads from URL: {url}...")
            text = mailer.extract_text_from_url(url)
            if text:
                print("Extracting structured leads from webpage text using AI...")
                leads = await mailer.parse_leads_from_text(text)
        elif args.file.lower().endswith('.pdf'):
            print(f"Reading leads from PDF: {args.file}...")
            text = mailer.extract_text_from_pdf(args.file)
            if text:
                print("Extracting structured leads from PDF text using AI...")
                leads = await mailer.parse_leads_from_text(text)
        elif args.file.endswith('.csv'):
            try:
                import pandas as pd
                df = pd.read_csv(args.file)
                leads = df.to_dict('records')
            except ImportError:
                import csv
                with open(args.file, mode='r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    leads = list(reader)
        elif args.file.endswith(('.xls', '.xlsx')):
            import pandas as pd
            df = pd.read_excel(args.file)
            leads = df.to_dict('records')
        else:
            print("Error: Unsupported input. Use CSV, PDF, or a URL.")
            return
    except Exception as e:
        print(f"Error loading leads: {e}")
        return

    if not leads:
        print("No leads found or extraction failed.")
        return

    # BULK APPROVAL LOOP
    while True:
        # Custom Instructions
        instructions = args.context
        if not instructions:
            print("\n--- AI Email Drafting Instructions ---")
            print("What should the email say? (e.g., 'Invite them to judge a hackathon at VJTI on March 18th')")
            instructions = input("Instructions: ").strip()
            if not instructions:
                print("Error: Instructions are required.")
                return

        # Generate ONE sample draft to show the user
        first_lead = leads[0]
        sample_email = first_lead.get('email') or first_lead.get('Email') or "test@example.com"
        sample_name = first_lead.get('name') or first_lead.get('Name') or "Lead"
        
        print(f"\nGenerating a sample draft for {sample_name}...")
        sample_body = await mailer.generate_email_body(first_lead, instructions)
        
        print("\n" + "="*40)
        print("SAMPLE DRAFT (First Lead):")
        print(f"To: {sample_email}")
        print(f"Subject: {args.subject}")
        print(f"Body:\n{sample_body}")
        print("="*40)
        
        print("\nDo you want to send emails to ALL leads based on this style?")
        choice = input("(y) Yes, send all | (n) No, cancel | (r) Re-enter instructions: ").lower().strip()
        
        if choice == 'y':
            print(f"\n🚀 Starting bulk send to {len(leads)} leads...")
            break 
        elif choice == 'r':
            args.context = None # Reset so it asks again
            continue
        else:
            print("Operation cancelled.")
            return

    # BULK SENDING EXECUTION
    for i, lead_data in enumerate(leads):
        email = lead_data.get('email') or lead_data.get('Email') or lead_data.get('EMAIL')
        name = lead_data.get('name') or lead_data.get('Name') or lead_data.get('NAME') or "there"
        
        if not email:
            print(f"[{i+1}/{len(leads)}] Skipping: No email found.")
            continue
        
        email = str(email).strip().replace('[', '').replace(']', '').replace("'", "").replace('"', '')

        # For the first one, we already have the body
        if i == 0:
            body = sample_body
        else:
            print(f"[{i+1}/{len(leads)}] Drafting for {name}...")
            body = await mailer.generate_email_body(lead_data, instructions)
        
        success = mailer.send_email(email, args.subject, body, args.attachment)
        if success:
            print(f"✅ Sent to {email}")
            await mailer.log_lead_to_supabase(lead_data, body, "sent")
        else:
            print(f"❌ Failed for {email}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
