
import os
import json
from app import app

def test_voice_alert_trigger():
    print("Testing Voice Alert Trigger...")
    
    # Mock transcribed text with unsafe words
    test_text = "You won a prize! Send your OTP for verification."
    
    # Create a test client
    with app.test_client() as client:
        # Mock the voice upload request
        # We don't need a real file if we pass the text directly
        response = client.post('/api/voice/upload', data={
            'text': test_text,
            'source': 'test_script'
        })
        
        print(f"Status Code: {response.status_code}")
        data = json.loads(response.data)
        print(f"Final Decision: {data.get('final_decision')}")
        print(f"Alert Status: {data.get('alert_status')}")
        
        if data.get('final_decision') == 'UNSAFE' and data.get('alert_status', {}).get('triggered'):
            print("[SUCCESS] Alert was triggered for unsafe content.")
            if data.get('alert_status', {}).get('email_sent'):
                print("[SUCCESS] Email alert reported as sent.")
            else:
                print("[WARN] Email alert not sent. Check console logs for error details.")
        else:
            print("[FAILURE] Alert logic failed to trigger.")

if __name__ == "__main__":
    test_voice_alert_trigger()
