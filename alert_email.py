"""
Parent Alert Email System
This module sends email alerts to parents when unsafe content is detected
in their child's messages.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime


class ParentAlertSystem:
    """Class to handle parent email alerts"""
    
    def __init__(self, sender_email, sender_password, parent_email):
        """
        Initialize the alert system.
        
        Args:
            sender_email (str): Email address to send alerts from (Gmail)
            sender_password (str): App password for the sender email
            parent_email (str or list): Parent's email address(es) to receive alerts
                                      Can be a single string, comma-separated string, or list of strings.
        """
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.parent_email = parent_email
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
    
    def send_alert(self, message, prediction_result, child_name="Child", dashboard_url="http://127.0.0.1:5000/dashboard"):
        """
        Send a professional security alert email to the parent(s).
        
        Args:
            message (str): The unsafe message detected
            prediction_result (dict): Prediction details from the AI model
            child_name (str): Name of the child (optional)
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Handle multiple recipients
            recipients = self.parent_email
            if isinstance(recipients, list):
                recipients_str = ", ".join(recipients)
            else:
                recipients_str = recipients
                if not isinstance(recipients_str, str):
                    recipients_str = str(recipients_str)
            
            # Extract metrics
            severity = (prediction_result.get('severity') or 'high').lower()
            threat_type = prediction_result.get('threat_category', 'Security Risk').upper()
            risk_score = prediction_result.get('risk_score', 'N/A')
            confidence = prediction_result.get('ai_confidence', 'N/A')
            
            # Determine security colors
            # Green -> Safe, Orange -> Spam, Red -> Threat
            is_spam = threat_type == 'SCAM'
            status_color = "#f59e0b" if is_spam else "#ef4444" 
            if prediction_result.get('final_decision') == 'SAFE':
                status_color = "#10b981"
            
            # Highlight detected message if threat
            message_style = f"background-color: {status_color}15; border-left: 4px solid {status_color}; color: {'#d32f2f' if not is_spam else '#856404'};"

            # Create email message
            email_message = MIMEMultipart("alternative")
            email_message["Subject"] = f"[ALERT] {threat_type} Detected - Immediate Action Required"
            email_message["From"] = f"AI Voice Guardian Security <{self.sender_email}>"
            email_message["To"] = recipients_str
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            html_body = f"""
            <html>
                <body style="font-family: 'Segoe UI', Arial, sans-serif; padding: 20px; background-color: #0f172a; color: #f8fafc;">
                    <div style="max-width: 600px; margin: 0 auto; background-color: #1e293b; border: 1px solid #334155; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 25px rgba(0,0,0,0.5);">
                        
                        <!-- Header -->
                        <div style="background-color: {status_color}; padding: 25px; text-align: center;">
                            <h1 style="color: white; margin: 0; font-size: 24px; text-transform: uppercase; letter-spacing: 2px;">
                                �️ AI Voice Guardian Security
                            </h1>
                        </div>
                        
                        <div style="padding: 30px;">
                            <h2 style="color: {status_color}; margin-top: 0; font-size: 20px;">
                                [SECURITY INCIDENT] {threat_type} DETECTED
                            </h2>
                            
                            <p style="color: #94a3b8; font-size: 16px;">
                                A potential security threat has been intercepted on <b>{child_name}'s</b> account.
                            </p>

                            <!-- Detected Content -->
                            <div style="{message_style} padding: 20px; border-radius: 8px; margin: 25px 0;">
                                <h3 style="margin-top: 0; font-size: 14px; text-transform: uppercase;">Detected Conversation/Message:</h3>
                                <p style="font-size: 16px; line-height: 1.6; margin-bottom: 0;">
                                    "{message}"
                                </p>
                            </div>

                            <!-- Metrics Grid -->
                            <table style="width: 100%; border-collapse: collapse; margin-bottom: 25px;">
                                <tr>
                                    <td style="padding: 10px; border-bottom: 1px solid #334155;">
                                        <span style="color: #94a3b8; font-size: 12px; text-transform: uppercase;">Alert Type</span><br>
                                        <b style="color: {status_color};">{threat_type}</b>
                                    </td>
                                    <td style="padding: 10px; border-bottom: 1px solid #334155;">
                                        <span style="color: #94a3b8; font-size: 12px; text-transform: uppercase;">Risk Score</span><br>
                                        <b style="color: {status_color};">{risk_score}%</b>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding: 10px; border-bottom: 1px solid #334155;">
                                        <span style="color: #94a3b8; font-size: 12px; text-transform: uppercase;">Confidence Level</span><br>
                                        <b>{confidence}%</b>
                                    </td>
                                    <td style="padding: 10px; border-bottom: 1px solid #334155;">
                                        <span style="color: #94a3b8; font-size: 12px; text-transform: uppercase;">Date & Time</span><br>
                                        <b>{timestamp}</b>
                                    </td>
                                </tr>
                            </table>

                            <div style="text-align: center; margin-top: 30px;">
                                <a href="{dashboard_url}" style="background-color: {status_color}; color: white; padding: 14px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 16px; display: inline-block; box-shadow: 0 4px 12px rgba(0,0,0,0.2);">
                                    OPEN SECURITY DASHBOARD
                                </a>
                            </div>

                            <div style="margin-top: 40px; border-top: 1px solid #334155; padding-top: 20px; text-align: center;">
                                <p style="font-size: 12px; color: #64748b; margin: 0;">
                                    This is an automated AI security notification.<br>
                                    Sent to registered guardian: <b>{recipients_str}</b>
                                </p>
                            </div>
                        </div>
                    </div>
                </body>
            </html>
            """
            
            email_message.attach(MIMEText(html_body, "html"))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(email_message)
            
            print(f"[SUCCESS] Security Alert sent to {self.parent_email}")
            return True
        except Exception as e:
            print(f"[ERROR] Security Alert failed: {str(e)}")
            return False
    
    def test_connection(self):
        """Test if email configuration is correct"""
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
            print("[SUCCESS] Email configuration is correct!")
            return True
        except Exception as e:
            print(f"[ERROR] Email configuration error: {str(e)}")
            return False


# Demo/Testing
if __name__ == "__main__":
    print("="*70)
    print("PARENT ALERT EMAIL SYSTEM - DEMO MODE")
    print("="*70)
    
    print("\n[!] EMAIL CONFIGURATION REQUIRED")
    print("─"*70)
    print("\nTo use this module, you need to:")
    print("1. Enable 2-Factor Authentication on your Gmail account")
    print("2. Generate an App Password from Google Account settings")
    print("3. Update the email credentials below\n")
    
    # IMPORTANT: Configure these before using
    import os
    SENDER_EMAIL = "sujikiru2006@gmail.com"  # Your Gmail address
    SENDER_PASSWORD = os.environ.get("uofs xgwc pgmv gsnk", "uofs xgwc pgmv gsnk")   # Your Gmail App Password
    PARENT_EMAIL = "sujikiru2006@gmail.com" # Parent's email address
    
    print("Current Configuration:")
    print(f"  Sender Email: {SENDER_EMAIL}")
    print(f"  Parent Email: {PARENT_EMAIL}")
    print(f"  Password: {'*' * len(SENDER_PASSWORD)}")
    print()
    
    # Check if user has configured the email
    if SENDER_EMAIL == "placeholder@example.com":
        print("[ERROR] Please configure your email credentials in the code before testing!")
        print("\n[INFO] How to get Gmail App Password:")
        print("   1. Go to https://myaccount.google.com/")
        print("   2. Security -> 2-Step Verification -> App passwords")
        print("   3. Generate password for 'Mail' application")
        print("   4. Copy the password and update SENDER_PASSWORD variable")
        print("\n" + "="*70)
    else:
        # Initialize alert system
        alert_system = ParentAlertSystem(SENDER_EMAIL, SENDER_PASSWORD, PARENT_EMAIL)
        
        # Test connection
        print("\n[INFO] Testing email connection...")
        if alert_system.test_connection():
            # Send test alert
            print("\n[INFO] Sending test alert email...\n")
            
            test_message = "You won a prize! Share your OTP immediately!"
            test_prediction = {
                'ai_prediction': 'UNSAFE',
                'keyword_check': 'UNSAFE',
                'final_decision': 'UNSAFE',
                'reason': 'Both AI and keywords detected scam content',
                'matched_keywords': ['otp', 'prize']
            }
            
            alert_system.send_alert(test_message, test_prediction, child_name="Test Child")
            
            print("\n" + "="*70)
            print("[SUCCESS] Demo completed! Check the parent's inbox.")
            print("="*70)
        else:
            print("\n[ERROR] Email connection failed. Please check your credentials.")
    
    print("\n[INFO] Usage in production:")
    print("   from alert_email import ParentAlertSystem")
    print("   alert = ParentAlertSystem(sender, password, parent)")
    print("   alert.send_alert(message, prediction_result)")
    print()
