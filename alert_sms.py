"""
Free SMS Alert System using Email-to-SMS Gateway
No cost - uses carrier email gateways to send SMS
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, Any

# Email-to-SMS Gateway mappings (100% FREE!)
EMAIL_TO_SMS_GATEWAYS = {
    "verizon": "@vtext.com",
    "att": "@txt.att.net",
    "tmobile": "@tmomail.net",
    "sprint": "@messaging.sprintpcs.com",
    "boost": "@sms.myboostmobile.com",
    "cricket": "@sms.cricketwireless.net",
    "uscellular": "@email.uscc.net",
    "virgin": "@vmobl.com",
    "metropcs": "@mymetropcs.com",
    "tracfone": "@mmst5.tracfone.com",
    "mint": "@mailmymobile.net",
    "fi": "@msg.fi.google.com"
}


class FreeSMSAlert:
    """Free SMS alerts using email-to-SMS gateway"""
    
    def __init__(self, sender_email: str, sender_password: str):
        """
        Initialize SMS alert system
        
        Args:
            sender_email: Gmail address
            sender_password: Gmail app password
        """
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
    
    def send_sms(self, phone_number: str, carrier: str, message: str,
                 child_name: str = "Child") -> bool:
        """
        Send SMS via email-to-SMS gateway (FREE!)
        
        Args:
            phone_number: Phone number (digits only, e.g., "1234567890")
            carrier: Carrier name (e.g., "verizon", "att", "tmobile")
            message: Message text (keep under 160 characters for best results)
            child_name: Name of the child
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Get carrier gateway
            gateway = EMAIL_TO_SMS_GATEWAYS.get(carrier.lower())
            if not gateway:
                print(f"❌ Unsupported carrier: {carrier}")
                print(f"   Supported carriers: {', '.join(EMAIL_TO_SMS_GATEWAYS.keys())}")
                return False
            
            # Clean phone number (remove non-digits)
            phone_clean = ''.join(filter(str.isdigit, phone_number))
            
            # Create SMS email address
            sms_email = phone_clean + gateway
            
            # Create email message
            email_message = MIMEMultipart()
            email_message["From"] = self.sender_email
            email_message["To"] = sms_email
            email_message["Subject"] = "Child Safety Alert"
            
            # Attach message (plain text for SMS)
            email_message.attach(MIMEText(message, "plain"))
            
            # Send via SMTP
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(email_message)
            
            print(f"✅ SMS sent to {phone_number} via {carrier}")
            return True
            
        except Exception as e:
            print(f"❌ Error sending SMS: {str(e)}")
            return False
    
    def send_alert_sms(self, phone_number: str, carrier: str,
                       prediction_result: Dict[str, Any], child_name: str = "Child") -> bool:
        """
        Send formatted safety alert via SMS
        
        Args:
            phone_number: Phone number
            carrier: Carrier name
            prediction_result: Prediction details from AI
            child_name: Name of the child
            
        Returns:
            True if sent successfully
        """
        # Create concise SMS message (SMS has character limits)
        severity = prediction_result.get('severity', 'medium').upper()
        threat_category = prediction_result.get('threat_category', 'threat').upper()
        
        message = f"""🚨 CHILD SAFETY ALERT

{child_name} received UNSAFE message!

Threat: {threat_category}
Severity: {severity}

Message: "{prediction_result.get('message', '')[:80]}..."

Check your email for full details.

- Child Mobile Safety System"""
        
        # Keep message under 160 characters for single SMS
        if len(message) > 160:
            message = f"""🚨 SAFETY ALERT
{child_name} received {severity} {threat_category} message.
Check email for details.
- Safety System"""
        
        return self.send_sms(phone_number, carrier, message, child_name)
    
    def test_connection(self) -> bool:
        """Test if email configuration is correct"""
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
            print("✅ Email/SMS configuration is correct!")
            return True
        except Exception as e:
            print(f"❌ Configuration error: {str(e)}")
            return False


if __name__ == "__main__":
    print("="*70)
    print("FREE SMS ALERT SYSTEM - DEMO")
    print("="*70)
    
    print("\n📱 Email-to-SMS Gateway (100% FREE!)")
    print("─"*70)
    print("\nHow it works:")
    print("  • Uses your carrier's email-to-SMS gateway")
    print("  • No cost, no API keys needed")
    print("  • Works with any Gmail account")
    print("  • Delivers as regular SMS to phone")
    
    print(f"\n📋 Supported Carriers ({len(EMAIL_TO_SMS_GATEWAYS)}):")
    for carrier in sorted(EMAIL_TO_SMS_GATEWAYS.keys()):
        print(f"  • {carrier.capitalize()}")
    
    print("\n⚠️  CONFIGURATION REQUIRED")
    print("─"*70)
    
    import os
    # Configuration
    SENDER_EMAIL = "sujikiru2006@gmail.com"
    SENDER_PASSWORD = os.environ.get("uofs xgwc pgmv gsnk", "uofs xgwc pgmv gsnk")
    
    # Test recipient
    TEST_PHONE = "9025297394"  # 10-digit phone number
    TEST_CARRIER = "verizon"   # Change to your carrier
    
    print(f"\nCurrent Configuration:")
    print(f"  Sender Email: {SENDER_EMAIL}")
    print(f"  Test Phone: {TEST_PHONE}")
    print(f"  Carrier: {TEST_CARRIER}")
    
    if SENDER_EMAIL == "placeholder@example.com":
        print("\n❌ Please configure your email credentials first!")
        print("\n📖 Setup Instructions:")
        print("   1. Update SENDER_EMAIL with your Gmail")
        print("   2. Update SENDER_PASSWORD with Gmail App Password")
        print("   3. Update TEST_PHONE with your phone number")
        print("   4. Update TEST_CARRIER with your carrier")
        print("\n💡 Get Gmail App Password:")
        print("   https://myaccount.google.com/apppasswords")
    else:
        # Initialize SMS system
        sms_system = FreeSMSAlert(SENDER_EMAIL, SENDER_PASSWORD)
        
        # Test connection
        print("\n🔍 Testing email connection...")
        if sms_system.test_connection():
            # Send test SMS
            print("\n📤 Sending test SMS...")
            
            test_prediction = {
                'message': 'You won a prize! Share your OTP now!',
                'severity': 'high',
                'threat_category': 'scam',
                'final_decision': 'UNSAFE'
            }
            
            success = sms_system.send_alert_sms(
                TEST_PHONE,
                TEST_CARRIER,
                test_prediction,
                child_name="Test Child"
            )
            
            if success:
                print("\n✅ Test SMS sent! Check your phone.")
                print("   (May take 1-2 minutes to arrive)")
            else:
                print("\n❌ Failed to send SMS. Check phone number and carrier.")
        else:
            print("\n❌ Email connection failed. Check credentials.")
    
    print("\n💡 Usage in production:")
    print("   from alert_sms import FreeSMSAlert")
    print("   sms = FreeSMSAlert(email, password)")
    print("   sms.send_alert_sms(phone, carrier, prediction_result)")
    print("\n" + "="*70)
