import os
import sys
import json
import argparse
import httpx
from dotenv import load_dotenv
from typing import List, Dict, Any

# Load environment variables from .env file
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

class LeadExtractor:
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

    def extract_leads(self, text: str) -> List[Dict[str, str]]:
        """
        Uses Groq (via direct REST API) to extract lead information from the provided text.
        """
        prompt = f"""
        Extract a list of leads from the following text. 
        For each lead, identify their:
        - name
        - email
        - company
        - role

        Text:
        {text}

        Return a JSON array of objects with keys: "name", "email", "company", "role".
        If a piece of information is missing, use "N/A".
        Return ONLY the JSON.
        """

        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"}
        }

        try:
            print(f"Processing with Groq ({self.model}) via REST API...")
            with httpx.Client() as client:
                response = client.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                
                content_text = result['choices'][0]['message']['content']
                data = json.loads(content_text)
                
                if isinstance(data, dict):
                    for val in data.values():
                        if isinstance(val, list):
                            return val
                    return []
                return data if isinstance(data, list) else []
                
        except Exception as e:
            print(f"Error calling Groq API: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"Response: {e.response.text}")
            return []

    def print_table(self, leads: List[Dict[str, str]]):
        if not leads:
            print("\nNo leads found.")
            return

        headers = ["Name", "Email", "Company", "Role"]
        keys = ["name", "email", "company", "role"]
        
        widths = [len(h) for h in headers]
        for lead in leads:
            for i, key in enumerate(keys):
                val = str(lead.get(key, "N/A"))
                widths[i] = max(widths[i], len(val))

        separator = "+" + "+".join(["-" * (w + 2) for w in widths]) + "+"
        print("\nExtracted Leads Table (Groq):")
        print(separator)
        header_row = "|" + "|".join([f" {headers[i].ljust(widths[i])} " for i in range(len(headers))]) + "|"
        print(header_row)
        print(separator)

        for lead in leads:
            row = "|" + "|".join([f" {str(lead.get(keys[i], 'N/A')).ljust(widths[i])} " for i in range(len(keys))]) + "|"
            print(row)
        print(separator)

def main():
    parser = argparse.ArgumentParser(description="Extract leads from text or files using ChatGPT.")
    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument("--prompt", type=str, help="Text prompt to extract leads from.")
    group.add_argument("--file", type=str, help="Path to a text file to extract leads from.")

    args = parser.parse_args()

    input_text = ""
    if args.prompt:
        input_text = args.prompt
    elif args.file:
        if not os.path.exists(args.file):
            print(f"Error: File '{args.file}' not found.")
            sys.exit(1)
        with open(args.file, 'r', encoding='utf-8') as f:
            input_text = f.read()
    else:
        print("\n=== ChatGPT Lead Extractor (Interactive Mode) ===")
        print("Enter the text you want to extract leads from.")
        print("Type your text below and press Enter on an EMPTY line to finish:")
        
        lines = []
        while True:
            try:
                line = input("> ")
                if not line:
                    break
                lines.append(line)
            except EOFError:
                break
        input_text = "\n".join(lines).strip()
        
        if not input_text:
            print("No input provided. Exiting.")
            return

    extractor = LeadExtractor()
    leads = extractor.extract_leads(input_text)
    extractor.print_table(leads)

if __name__ == "__main__":
    main()
