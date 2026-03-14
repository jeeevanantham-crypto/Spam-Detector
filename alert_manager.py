"""
Alert Manager - Unified Alert Orchestration System
Manages all alert channels (email, SMS) with smart routing and throttling
"""

import os
import smtplib
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from alert_email import ParentAlertSystem
from alert_sms import FreeSMSAlert
from database import SafetyDatabase
from config import Config

class AlertManager:
    """Unified alert management system"""
    
    def __init__(self, config: Config = None, database: SafetyDatabase = None):
        """
        Initialize alert manager
        
        Args:
            config: Configuration object
            database: Database object
        """
        self.config = config or Config()
        self.database = database or SafetyDatabase()
        
        # Get email configuration from config object
        email_cfg = self.config.get_email_config()
        email_sender = email_cfg.get('sender_email', "sujikiru2006@gmail.com")
        email_password = email_cfg.get('sender_password', "uofs xgwc pgmv gsnk")
        
        # Initialize email alert system
        self.email_system = ParentAlertSystem(
            email_sender,
            email_password,
            ""  # We'll set recipient per-alert
        )
        
        # Initialize SMS alert system
        self.sms_system = FreeSMSAlert(
            email_sender,
            email_password
        )
        
        # Alert throttling
        self.last_alert_time = {}
    
    def should_send_alert(self, parent_email: str, severity: str, 
                         min_severity: str, bypass_throttle: bool = False) -> bool:
        """
        Determine if alert should be sent based on preferences and throttling
        
        Args:
            parent_email: Parent's email
            severity: Current message severity
            min_severity: Parent's minimum severity preference
            bypass_throttle: If True, ignore the time throttle
            
        Returns:
            True if alert should be sent
        """
        if bypass_throttle:
            return True

        # Check severity threshold
        severity_order = ['low', 'medium', 'high', 'critical']
        try:
            cur_idx = severity_order.index(severity.lower())
            min_idx = severity_order.index(min_severity.lower())
            if cur_idx < min_idx:
                return False
        except ValueError:
            pass # Default to send if severity not in list
        
        # Check throttling
        alert_settings = self.config.get_alert_settings()
        throttle_minutes = alert_settings.get('alert_throttle_minutes', 5)
        
        if parent_email in self.last_alert_time:
            time_since_last = datetime.now() - self.last_alert_time[parent_email]
            if time_since_last < timedelta(minutes=throttle_minutes):
                print(f"[THROTTLED] Alert throttled for {parent_email} (last alert {time_since_last.seconds//60} min ago)")
                return False
        
        return True
    
    def send_alerts(self, message_id: int, prediction_result: Dict[str, Any],
                   child_name: str = None, bypass_throttle: bool = False) -> Dict[str, Any]:
        """
        Send alerts to all configured parents based on their preferences
        
        Args:
            message_id: Database message ID
            prediction_result: Prediction details
            child_name: Name of the child
            bypass_throttle: Whether to bypass the time throttle (for immediate alerts)
            
        Returns:
            Dictionary with alert results
        """
        if child_name is None:
            child_name = self.config.config.get('child', {}).get('name', 'Child')
        
        severity = prediction_result.get('severity', 'medium')
        results = {
            'email_sent': [],
            'email_failed': [],
            'sms_sent': [],
            'sms_failed': [],
            'throttled': []
        }
        
        # Get all parent contacts
        parents = self.config.get_parents()
        
        for parent in parents:
            parent_name = parent['name']
            parent_email = parent['email']
            preferences = parent.get('alert_preferences', {})
            
            # Check if should send based on severity and throttling
            min_severity = preferences.get('min_severity', 'medium')
            
            if not self.should_send_alert(parent_email, severity, min_severity, bypass_throttle):
                results['throttled'].append(parent_name)
                continue
            
            # Send email alert
            if preferences.get('email', True) and self.email_system:
                try:
                    # Temporarily set parent email
                    self.email_system.parent_email = parent_email
                    
                    success = self.email_system.send_alert(
                        prediction_result.get('message', ''),
                        prediction_result,
                        child_name,
                        dashboard_url=self.config.get_dashboard_url()
                    )
                    
                    if success:
                        results['email_sent'].append(parent_name)
                        # Save alert to database
                        self.database.save_alert(
                            message_id, 'email', parent_name, parent_email, 'sent'
                        )
                    else:
                        results['email_failed'].append(parent_name)
                        self.database.save_alert(
                            message_id, 'email', parent_name, parent_email, 'failed'
                        )
                except Exception as e:
                    print(f"[ERROR] Email error for {parent_name}: {e}")
                    results['email_failed'].append(parent_name)
            
            # Send SMS alert
            if preferences.get('sms', False) and self.sms_system:
                phone = parent.get('phone', '')
                carrier = parent.get('carrier', '')
                
                if phone and carrier:
                    try:
                        success = self.sms_system.send_alert_sms(
                            phone, carrier, prediction_result, child_name
                        )
                        
                        if success:
                            results['sms_sent'].append(parent_name)
                            self.database.save_alert(
                                message_id, 'sms', parent_name, phone, 'sent'
                            )
                        else:
                            results['sms_failed'].append(parent_name)
                            self.database.save_alert(
                                message_id, 'sms', parent_name, phone, 'failed'
                            )
                    except Exception as e:
                        print(f"[ERROR] SMS error for {parent_name}: {e}")
                        results['sms_failed'].append(parent_name)
            
            # Update last alert time
            self.last_alert_time[parent_email] = datetime.now()
        
        return results
    
    def send_test_alert(self, parent_index: int = 0) -> bool:
        """
        Send a test alert to verify configuration
        
        Args:
            parent_index: Index of parent to test (default: 0)
            
        Returns:
            True if successful
        """
        parents = self.config.get_parents()
        if not parents or parent_index >= len(parents):
            print("[ERROR] No parent configured at index", parent_index)
            return False
        
        parent = parents[parent_index]
        child_name = self.config.config.get('child', {}).get('name', 'Test Child')
        
        # Create test prediction
        test_prediction = {
            'message': 'TEST ALERT: You won a prize! Share your OTP now!',
            'final_decision': 'UNSAFE',
            'ai_prediction': 'UNSAFE',
            'ai_confidence': 95.5,
            'keyword_check': 'UNSAFE',
            'matched_keywords': ['prize', 'otp'],
            'severity': 'high',
            'threat_category': 'scam',
            'reason': 'This is a TEST alert from the Child Mobile Safety System'
        }
        
        # Save test message to database
        message_id = self.database.save_message(test_prediction)
        
        # Send alerts
        print(f"\n[INFO] Sending test alert to: {parent['name']}")
        results = self.send_alerts(message_id, test_prediction, child_name)
        
        # Print results
        print(f"\n[SUCCESS] Email sent to: {', '.join(results['email_sent']) if results['email_sent'] else 'None'}")
        print(f"[SUCCESS] SMS sent to: {', '.join(results['sms_sent']) if results['sms_sent'] else 'None'}")
        
        if results['email_failed']:
            print(f"[ERROR] Email failed: {', '.join(results['email_failed'])}")
        if results['sms_failed']:
            print(f"[ERROR] SMS failed: {', '.join(results['sms_failed'])}")
        
        return bool(results['email_sent'] or results['sms_sent'])
    
    def get_alert_summary(self) -> str:
        """Get summary of alert configuration"""
        parents = self.config.get_parents()
        summary = f"Alert Manager Status:\n"
        summary += f"  Parents configured: {len(parents)}\n"
        summary += f"  Email system: {'[READY]' if self.email_system else '[NOT CONFIGURED]'}\n"
        summary += f"  SMS system: {'[READY]' if self.sms_system else '[NOT CONFIGURED]'}\n"
        
        if parents:
            summary += f"\nParent Contacts:\n"
            for i, parent in enumerate(parents, 1):
                prefs = parent.get('alert_preferences', {})
                summary += f"  {i}. {parent['name']}\n"
                summary += f"     Email: {parent['email']} ({'[ON]' if prefs.get('email') else '[OFF]'})\n"
                if parent.get('phone'):
                    summary += f"     SMS: {parent['phone']} ({'[ON]' if prefs.get('sms') else '[OFF]'})\n"
                summary += f"     Min Severity: {prefs.get('min_severity', 'medium')}\n"
        
        return summary


if __name__ == "__main__":
    print("="*70)
    print("ALERT MANAGER - DEMO")
    print("="*70)
    
    # Initialize
    config = Config()
    database = SafetyDatabase()
    alert_manager = AlertManager(config, database)
    
    # Show summary
    import os
    print("\n" + alert_manager.get_alert_summary())
    
    # Check if configured
    if not config.is_configured():
        print("\n[!] CONFIGURATION REQUIRED")
        print("─"*70)
        print("\nPlease configure the system first:")
        print("  1. Edit config.json")
        print("  2. Update email credentials")
        print("  3. Add parent contact information")
        print("\nOr run: python setup_config.py")
    else:
        print("\n[SUCCESS] System is configured!")
        print("\n[INFO] To send a test alert, uncomment the line below:")
        print("   # alert_manager.send_test_alert()")
        
        # Uncomment to test:
        # alert_manager.send_test_alert()
    
    print("\n" + "="*70)
