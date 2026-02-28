import os, imaplib, email
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

IMAP_SERVER = os.getenv("IMAP_SERVER", "imap.gmail.com")
IMAP_PORT = int(os.getenv("IMAP_PORT", "993"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

def test_imap():
    print(f"--- IMAP Diagnostics ---")
    print(f"Server: {IMAP_SERVER}:{IMAP_PORT}")
    print(f"Email: {SENDER_EMAIL}")
    
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("ERROR: Credentials missing in .env")
        return

    try:
        print("Connecting to server...")
        mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        print("Logging in...")
        mail.login(SENDER_EMAIL, SENDER_PASSWORD)
        print("SUCCESS: Login successful!")
        
        print("Listing folders...")
        status, folders = mail.list()
        for f in folders:
            print(f" - {f.decode()}")
            
        mail.select("inbox")
        print("Searching for messages since yesterday...")
        from_date = (datetime.now()).strftime("%d-%b-%Y")
        status, messages = mail.search(None, f'(SINCE "{from_date}")')
        
        if status == "OK":
            ids = messages[0].split()
            print(f"Found {len(ids)} messages in Inbox since {from_date}.")
            if len(ids) > 0:
                print(f"Latest Message ID: {ids[-1].decode()}")
        else:
            print(f"Search failed with status: {status}")
            
        mail.logout()
        print("--- Diagnostic Complete ---")
        
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")
        print("\nPossible fixes:")
        print("1. Ensure IMAP is enabled in your Gmail settings.")
        print("2. Use an 'App Password' if 2FA is enabled.")
        print("3. Check if your firewall blocks port 993.")

if __name__ == "__main__":
    test_imap()
