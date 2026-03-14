import os
import smtplib
import json
from email.mime.text import MIMEText
from typing import Dict, Any
from config import Config

EMAIL_ADDRESS = "sujikiru2006@gmail.com"
EMAIL_PASSWORD = "uofs xgwc pgmv gsnk"

def send_email(message, classification, risk_score):
    """
    Sends a security alert email notification using the specific 
    AI Cybersecurity Monitoring System format.
    """
    sender = EMAIL_ADDRESS
    app_password = EMAIL_PASSWORD

    
    subject = f"⚠ SECURITY ALERT: {classification} Detected"

    body = f"""
AI SECURITY ALERT NOTIFICATION

Classification : {classification}
Risk Score     : {risk_score}/100

Flagged Message:
{message}

Action: Immediate review recommended.
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = sender # As per user requirement: msg["To"] = EMAIL_ADDRESS (same as sender)

    print(f"Attempting to send security alert from {sender}...")

    try:
        # Standard SMTP with TLS
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender, app_password)
        server.sendmail(sender, sender, msg.as_string())
        server.quit()
        print("Alert email sent successfully")
    except Exception as e:
        print(f"Email sending failed: {e}")
        # Secondary attempt via SSL if TLS fails
        try:
            print("Retrying via SSL (Port 465)...")
            server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
            server.login(sender, app_password)
            server.sendmail(sender, sender, msg.as_string())
            server.quit()
            print("Alert email sent successfully via SSL")
        except Exception as ssl_e:
            print(f"SSL retry failed: {ssl_e}")

def classify_message(message: str) -> Dict[str, Any]:
    """
    AI Cybersecurity Monitoring System - Classification logic.
    Categories: SAFE, SPAM, THREAT
    """
    message_lower = message.lower()
    
    classification = "SAFE"
    risk_score = 0
    confidence = 90
    alert_required = False

    # THREAT Guidelines
    threat_keywords = [
        "kill", "hurt", "beat", "murder", "bomb", "shoot", "stab", 
        "attack", "assault", "kidnap", "threaten", "suffer", "destroy",
        "hack", "illegal", "criminal", "die", "intimidate", "harm"
    ]
    
    # SPAM Guidelines
    spam_keywords = [
        "won", "prize", "otp", "click", "link", "claim", "offer", 
        "advertising", "money", "free", "lottery", "gift", "winner",
        "scam", "suspicious", "promotional"
    ]

    if any(kw in message_lower for kw in threat_keywords):
        classification = "THREAT"
        risk_score = 95
        confidence = 98
        alert_required = True
    
    elif any(kw in message_lower for kw in spam_keywords):
        classification = "SPAM"
        risk_score = 80
        confidence = 94
        alert_required = True
        
    else:
        classification = "SAFE"
        risk_score = 10
        confidence = 96
        alert_required = False

    # Return exactly requested JSON format
    result = {
        "classification": classification,
        "risk_score": risk_score,
        "confidence": confidence,
        "alert_required": alert_required
    }
    
    # Send email if alert is required
    if result["alert_required"]:
        send_email(message, result["classification"], result["risk_score"])
        
    return result

if __name__ == "__main__":
    # Test message
    test_msg = "You won a free gift! Click this link now: http://scam.com/claim"
    print(f"Analyzing: {test_msg}")
    print(json.dumps(classify_message(test_msg), indent=2))
