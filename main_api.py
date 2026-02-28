from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
import json
import httpx
from typing import Optional, List, Dict, Any
from personalized_mailer import PersonalizedMailer

app = FastAPI()

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, specify the actual origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

mailer = PersonalizedMailer()

@app.post("/api/extract-leads")
async def extract_leads(
    file: Optional[UploadFile] = File(None),
    url: Optional[str] = Form(None),
    text: Optional[str] = Form(None)
):
    """
    Unified endpoint to extract leads from a file, URL, or raw text.
    """
    extracted_leads = []
    
    try:
        if file:
            # Handle File Upload
            temp_path = f"temp_{file.filename}"
            with open(temp_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            if file.filename.lower().endswith('.pdf'):
                raw_text = mailer.extract_text_from_pdf(temp_path)
                extracted_leads = await mailer.parse_leads_from_text(raw_text)
            elif file.filename.lower().endswith('.csv'):
                try:
                    import pandas as pd
                    df = pd.read_csv(temp_path)
                    extracted_leads = df.to_dict('records')
                except ImportError:
                    import csv
                    with open(temp_path, mode='r', encoding='utf-8') as f:
                        reader = csv.DictReader(f)
                        extracted_leads = list(reader)
            elif file.filename.lower().endswith(('.xlsx', '.xls')):
                import pandas as pd
                df = pd.read_excel(temp_path)
                extracted_leads = df.to_dict('records')
            
            os.remove(temp_path)
            
        elif url:
            # Handle URL
            final_url = mailer.transform_google_sheets_url(url)
            raw_text = mailer.extract_text_from_url(final_url)
            if raw_text:
                extracted_leads = await mailer.parse_leads_from_text(raw_text)
                
        elif text:
            # Handle Raw Text
            extracted_leads = await mailer.parse_leads_from_text(text)
            
        else:
            raise HTTPException(status_code=400, detail="No input source provided (file, url, or text).")

        if extracted_leads:
            print(f"Persisting {len(extracted_leads)} extracted leads to Supabase...")
            for lead in extracted_leads:
                try:
                    # Pass empty body as it's not an outreach yet
                    # We only care about saving the lead data to the 'leads' table
                    await mailer.log_lead_to_supabase(lead, "", "discovered")
                except Exception as e:
                    print(f"Non-critical error persisting lead {lead.get('email')}: {e}")

        return {"status": "success", "leads": extracted_leads}

    except Exception as e:
        print(f"API Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate-reply")
async def generate_reply(data: Dict[str, Any]):
    """
    Generates an AI follow-up based on a lead's reply.
    """
    lead_data = data.get("lead", {})
    incoming_reply = data.get("reply_content", "")
    
    if not lead_data or not incoming_reply:
        raise HTTPException(status_code=400, detail="Missing lead data or reply content.")
    
    ai_draft = await mailer.generate_follow_up(lead_data, incoming_reply)
    return {"status": "success", "draft": ai_draft}

@app.post("/api/send-reply")
async def send_reply(
    lead_id: str = Form(...),
    email: str = Form(...),
    content: str = Form(...),
    subject: str = Form("Re: VJTI Hackathon Outreach"),
    attachment: Optional[UploadFile] = File(None)
):
    """
    Sends the final follow-up email with optional PDF attachment and logs it.
    """
    temp_attachment_path = None
    try:
        if attachment:
            temp_attachment_path = f"temp_reply_{attachment.filename}"
            with open(temp_attachment_path, "wb") as buffer:
                shutil.copyfileobj(attachment.file, buffer)
        
        # 1. Send via SMTP
        success = mailer.send_email(email, subject, content, attachment_path=temp_attachment_path)
        
        if success:
            # 2. Log to Supabase as a new outreach item
            from datetime import datetime, timezone
            headers = {
                "apikey": os.getenv("SUPABASE_KEY"),
                "Authorization": f"Bearer {os.getenv('SUPABASE_KEY')}",
                "Content-Type": "application/json"
            }
            outreach_payload = {
                "lead_id": lead_id,
                "type": "follow-up",
                "content": content,
                "status": "sent",
                "sent_at": datetime.now(timezone.utc).isoformat()
            }
            async with httpx.AsyncClient() as client:
                await client.post(f"{os.getenv('SUPABASE_URL')}/rest/v1/outreach", headers=headers, json=outreach_payload)
                
            return {"status": "success", "message": "Follow-up sent and logged."}
        else:
            raise HTTPException(status_code=500, detail="Failed to send email.")
            
    finally:
        if temp_attachment_path and os.path.exists(temp_attachment_path):
            os.remove(temp_attachment_path)

@app.post("/api/send-outreach")
async def send_outreach(data: Dict[str, Any]):
    """
    Triggers the actual email sending process for a list of leads.
    """
    leads = data.get("leads", [])
    instructions = data.get("instructions", "")
    subject = data.get("subject", "Invitation from VJTI")
    
    if not leads:
        raise HTTPException(status_code=400, detail="No leads provided.")
    
    results = {"success": [], "failed": []}
    
    for lead in leads:
        email = lead.get('email') or lead.get('Email')
        if not email: continue
        
        try:
            # Generate personalized body
            body = await mailer.generate_email_body(lead, instructions)
            # Send email
            success = mailer.send_email(email, subject, body)
            if success:
                results["success"].append(email)
                # Log to Supabase
                await mailer.log_lead_to_supabase(lead, body, "sent")
            else:
                results["failed"].append(email)
        except Exception as e:
            results["failed"].append(email)
            print(f"Failed to process {email}: {e}")
            
    return {"status": "complete", "results": results}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
