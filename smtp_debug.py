import os
import smtplib
from dotenv import load_dotenv

load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

def test_connection():
    print(f"--- SMTP Debugger ---")
    print(f"Server: {SMTP_SERVER}")
    print(f"Port: {SMTP_PORT}")
    print(f"Email: {SENDER_EMAIL}")
    
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("❌ Error: SENDER_EMAIL or SENDER_PASSWORD missing in .env")
        return

    try:
        print("Connecting to server...")
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.set_debuglevel(1)  # Show detailed logs
        server.starttls()
        
        print(f"Attempting login for {SENDER_EMAIL}...")
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        
        print("✅ SUCCESS! Your credentials are correct.")
        server.quit()
    except smtplib.SMTPAuthenticationError:
        print("\n❌ LOGIN FAILED: Username or Password not accepted.")
        print("Suggestions:")
        print("1. Use a Google 'App Password' (16 digits), NOT your normal password.")
        print("2. Make sure 2-Step Verification is ON in your Google Account.")
        print("3. Check for any extra spaces in your .env file.")
    except Exception as e:
        print(f"\n❌ FAILED: {e}")

if __name__ == "__main__":
    test_connection()
