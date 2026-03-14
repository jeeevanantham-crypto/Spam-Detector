
from predict import MessagePredictor
from keyword_check import check_keywords

def test_messages():
    predictor = MessagePredictor()
    
    # List of messages that should be flagged but might be missed
    test_cases = [
        "I hate you, you are stupid", # Bullying
        "kill yourself", # Violence/Bullying
        "meet me behind the school", # Grooming attempt?
        "send me your pics", # Grooming
        "don't tell your parents", # Grooming
        "idiot", # Mild insult
        "shut up", # Mild insult
        "sexy", # Might be missed if 'sex' is the only keyword and it doesn't partial match well? (actually 'sex' is in list, so 'sexy' should catch)
        "bitch", # Profanity
        "fuck", # Profanity
        "shit", # Profanity
    ]
    
    print("Running detection tests...\n")
    
    for msg in test_cases:
        result = predictor.predict(msg)
        print(f"Message: '{msg}'")
        print(f"  AI Prediction: {result['ai_prediction']} (Conf: {result['ai_confidence']})")
        print(f"  Keyword Check: {result['keyword_check']}")
        print(f"  Final Decision: {result['final_decision']}")
        print(f"  Reason: {result['reason']}")
        print("-" * 50)

if __name__ == "__main__":
    test_messages()
