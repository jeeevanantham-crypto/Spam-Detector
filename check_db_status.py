from database import SafetyDatabase
import json

def check_db():
    db = SafetyDatabase()
    print("--- RECENT MESSAGES ---")
    messages = db.get_message_history(limit=5)
    for m in messages:
        print(f"ID: {m['id']} | Decision: {m['final_decision']} | Text: {m['message_text'][:40]}")
    
    print("\n--- RECENT ALERTS ---")
    alerts = db.get_alerts(limit=5)
    for a in alerts:
        print(f"ID: {a['id']} | MsgID: {a['message_id']} | Type: {a['alert_type']} | To: {a['recipient_contact']} | Status: {a['status']}")

if __name__ == "__main__":
    check_db()
