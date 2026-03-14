"""
Configuration Management System
Centralized configuration for the Child Mobile Safety System
"""

import json
import os
from typing import List, Dict, Any

class Config:
    """Configuration manager for the safety system"""
    
    def __init__(self, config_file='config.json'):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            return self.create_default_config()
    
    def create_default_config(self) -> Dict[str, Any]:
        """Create default configuration"""
        default_config = {
            "email": {
                "sender_email": "sujikiru2006@gmail.com",
                "sender_password": "uofs xgwc pgmv gsnk",
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587
            },
            "parents": [
                {
                    "name": "PARENT (owner)",
                    "email": "sujikiru2006@gmail.com",
                    "phone": "+1234567890",  # For email-to-SMS
                    "carrier": "verizon",  # verizon, att, tmobile, sprint, etc.
                    "alert_preferences": {
                        "email": True,
                        "sms": False,
                        "min_severity": "medium"  # low, medium, high, critical
                    }
                }
            ],
            "child": {
                "name": "Child Name",
                "age": 10
            },
            "alert_settings": {
                "auto_alert_on_unsafe": True,
                "alert_throttle_minutes": 5,  # Minimum time between alerts
                "severity_thresholds": {
                    "low": 60,      # AI confidence >= 60%
                    "medium": 75,   # AI confidence >= 75%
                    "high": 85,     # AI confidence >= 85%
                    "critical": 95  # AI confidence >= 95% or specific keywords
                }
            },
            "threat_categories": {
                "scam": ["prize", "won", "otp", "verify", "account", "suspended"],
                "inappropriate": ["drugs", "alcohol", "violence"],
                "bullying": ["hate", "stupid", "ugly", "loser"],
                "grooming": ["secret", "don't tell", "meet", "alone"]
            },
            "dashboard_url": "http://127.0.0.1:5000/dashboard"
        }
        self.save_config(default_config)
        return default_config
    
    def save_config(self, config: Dict[str, Any] = None):
        """Save configuration to file"""
        if config is None:
            config = self.config
        with open(self.config_file, 'w') as f:
            json.dump(config, indent=4, fp=f)
    
    def get_parents(self) -> List[Dict[str, Any]]:
        """Get list of parent contacts"""
        return self.config.get('parents', [])
    
    def add_parent(self, name: str, email: str, phone: str = "", carrier: str = ""):
        """Add a new parent contact"""
        parent = {
            "name": name,
            "email": email,
            "phone": phone,
            "carrier": carrier,
            "alert_preferences": {
                "email": True,
                "sms": bool(phone and carrier),
                "min_severity": "medium"
            }
        }
        self.config['parents'].append(parent)
        self.save_config()
    
    def get_email_config(self) -> Dict[str, Any]:
        """Get email configuration with environment variable support"""
        email_cfg = self.config.get('email', {}).copy()
        # Prioritize environment variable for password if it exists
        env_password = os.environ.get('ALERT_EMAIL_PASSWORD')
        if env_password:
            email_cfg['sender_password'] = env_password
        return email_cfg
    
    def get_alert_settings(self) -> Dict[str, Any]:
        """Get alert settings"""
        return self.config.get('alert_settings', {})
    
    def get_threat_categories(self) -> Dict[str, List[str]]:
        """Get threat category keywords"""
        return self.config.get('threat_categories', {})
    
    def get_dashboard_url(self) -> str:
        """Get the public dashboard URL"""
        return self.config.get('dashboard_url', 'http://127.0.0.1:5000/dashboard')
    
    def update_email_config(self, sender_email: str, sender_password: str):
        """Update email configuration"""
        self.config['email']['sender_email'] = sender_email
        self.config['email']['sender_password'] = sender_password
        self.save_config()
    
    def is_configured(self) -> bool:
        """Check if system is properly configured"""
        email_config = self.get_email_config()
        if email_config.get('sender_email') != 'sujikiru2006@gmail.com':
            return False
        if not self.get_parents():
            return False
        return True


# Email-to-SMS Gateway mappings (FREE!)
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


if __name__ == "__main__":
    print("="*70)
    print("CONFIGURATION MANAGER - DEMO")
    print("="*70)
    
    config = Config()
    
    print("\n[INFO] Current Configuration:")
    print(f"   Email configured: {config.is_configured()}")
    print(f"   Number of parents: {len(config.get_parents())}")
    print(f"   Auto-alert enabled: {config.get_alert_settings().get('auto_alert_on_unsafe')}")
    
    print("\n[INFO] Parent Contacts:")
    for i, parent in enumerate(config.get_parents(), 1):
        print(f"   {i}. {parent['name']}")
        print(f"      Email: {parent['email']}")
        print(f"      Phone: {parent.get('phone', 'Not set')}")
        print(f"      Alerts: Email={parent['alert_preferences']['email']}, SMS={parent['alert_preferences']['sms']}")
    
    print(f"\n[INFO] Configuration saved to: {config.config_file}")
    print("\n[TIP] Edit config.json to customize settings!")
    print("="*70)
