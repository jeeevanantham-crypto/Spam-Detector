
import json
from alert_manager import AlertManager
from config import Config
from database import SafetyDatabase

def test_multi_mail():
    print("="*70)
    print("MULTI-MAIL ALERT VERIFICATION")
    print("="*70)
    
    # Initialize
    config = Config()
    database = SafetyDatabase()
    alert_manager = AlertManager(config, database)
    
    # Check config
    parents = config.get_parents()
    print(f"\n[INFO] Found {len(parents)} parents in configuration:")
    for i, p in enumerate(parents, 1):
        print(f"  {i}. {p['name']} ({p['email']})")
    
    if len(parents) < 2:
        print("\n[WARNING] Only one parent found. Multi-mail test may not be conclusive.")
    
    # Trigger a test alert
    print("\n[INFO] Triggering test alert for all parents...")
    
    # We'll use a high severity message to ensure it passes all min_severity thresholds
    test_prediction = {
        'message': 'URGENT: Your account has been suspended. Verify now!',
        'final_decision': 'UNSAFE',
        'ai_prediction': 'UNSAFE',
        'ai_confidence': 98.0,
        'keyword_check': 'UNSAFE',
        'matched_keywords': ['verify', 'account', 'suspended'],
        'severity': 'critical',
        'threat_category': 'scam',
        'reason': 'Multi-mail verification test'
    }
    
    # Save message to DB
    message_id = database.save_message(test_prediction)
    
    # Send alerts
    results = alert_manager.send_alerts(message_id, test_prediction)
    
    print("\n" + "-"*70)
    print("RESULTS:")
    print(f"  Emails sent to: {', '.join(results['email_sent']) if results['email_sent'] else 'None'}")
    print(f"  Emails failed for: {', '.join(results['email_failed']) if results['email_failed'] else 'None'}")
    print(f"  Throttled: {', '.join(results['throttled']) if results['throttled'] else 'None'}")
    print("-" * 70)
    
    if len(results['email_sent']) >= 2:
        print("\n[SUCCESS] Multi-mail alert system verified!")
    elif len(results['email_sent']) == 1:
        print("\n[PARTIAL] Only one email sent. Check if other parents have lower severity thresholds or if email is disabled.")
    else:
        print("\n[FAILURE] No emails were sent.")

if __name__ == "__main__":
    test_multi_mail()
