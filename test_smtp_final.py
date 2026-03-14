import smtplib
from email.mime.text import MIMEText

def test_smtp():
    sender = "sujikiru2006@gmail.com"
    password = "uofs xgwc pgmv gsnk"
    
    print(f"Testing SMTP login for {sender}...")
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.set_debuglevel(1)
        server.starttls()
        server.login(sender, password)
        print("LOGIN SUCCESS!")
        
        # Try sending a test email to self
        msg = MIMEText("Test email from SafetyGuard AI")
        msg["Subject"] = "SMTP Test"
        msg["From"] = sender
        msg["To"] = sender
        
        server.send_message(msg)
        print("SEND SUCCESS!")
        server.quit()
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    test_smtp()
