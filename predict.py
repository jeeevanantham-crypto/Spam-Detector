"""
Real-time Message Prediction Module
This module loads the trained AI model and makes predictions on new messages.
Perfect for demos and real-time testing!
"""

import pickle
import os
from keyword_check import check_keywords


class MessagePredictor:
    """Class to handle message predictions using the trained model"""
    
    def __init__(self):
        """Initialize the predictor by loading model and vectorizer"""
        self.model = None
        self.vectorizer = None
        self.load_model()
    
    def load_model(self):
        """Load the trained model and vectorizer from disk"""
        try:
            # Load the model
            with open('model.pkl', 'rb') as f:
                self.model = pickle.load(f)
            
            # Load the vectorizer
            with open('vectorizer.pkl', 'rb') as f:
                self.vectorizer = pickle.load(f)
            
            print("Model and vectorizer loaded successfully!")
            
        except FileNotFoundError:
            print("Error: Model files not found!")
            print("Please train the model first by running train_model.ipynb")
            self.model = None
            self.vectorizer = None
    
    def predict(self, message):
        """
        Predict whether a message is safe or unsafe.
        
        Args:
            message (str): The message to analyze
            
        Returns:
            dict: Prediction result with status and details
        """
        if self.model is None or self.vectorizer is None:
            return {
                'message': message,
                'status': 'ERROR',
                'ai_prediction': 'Model not loaded',
                'keyword_check': 'Not available',
                'final_decision': 'UNSAFE',
                'reason': 'Model not available - classified as unsafe by default'
            }
        
        # Step 1: Check keywords first (fast check)
        keyword_unsafe, matched_keywords = check_keywords(message)
        
        # Step 2: AI Model prediction
        message_tfidf = self.vectorizer.transform([message])
        ai_prediction = self.model.predict(message_tfidf)[0]
        confidence = max(self.model.predict_proba(message_tfidf)[0]) * 100
        
        # Step 3: Combine both results (if either says unsafe, it's unsafe)
        final_decision = 'UNSAFE' if (keyword_unsafe or ai_prediction == 'unsafe') else 'SAFE'
        
        # Determine reason
        if keyword_unsafe and ai_prediction == 'unsafe':
            reason = f"Both AI and keywords detected threat. Keywords: {', '.join(matched_keywords)}"
        elif keyword_unsafe:
            reason = f"Keyword detection flagged: {', '.join(matched_keywords)}"
        elif ai_prediction == 'unsafe':
            reason = f"AI model flagged as unsafe (confidence: {confidence:.1f}%)"
        else:
            reason = f"Message appears safe (AI confidence: {confidence:.1f}%)"
        
        return {
            'message': message,
            'status': 'SUCCESS',
            'ai_prediction': ai_prediction.upper(),
            'ai_confidence': f"{confidence:.2f}%",
            'keyword_check': 'UNSAFE' if keyword_unsafe else 'SAFE',
            'matched_keywords': matched_keywords if keyword_unsafe else [],
            'final_decision': final_decision,
            'reason': reason
        }


def print_prediction_result(result):
    """Pretty print the prediction result"""
    print("\n" + "="*70)
    print("MESSAGE SAFETY ANALYSIS RESULT")
    print("="*70)
    print(f"\nMessage: \"{result['message']}\"")
    print(f"\nAI Prediction: {result['ai_prediction']}")
    if 'ai_confidence' in result:
        print(f"   Confidence: {result['ai_confidence']}")
    print(f"\nKeyword Check: {result['keyword_check']}")
    if result['matched_keywords']:
        print(f"   Matched Keywords: {', '.join(result['matched_keywords'])}")
    print(f"\nFinal Decision: {result['final_decision']}")
    print(f"Reason: {result['reason']}")
    print("\n" + "="*70 + "\n")


# Main execution
if __name__ == "__main__":
    print("\n" + "="*70)
    print("CHILD MOBILE SAFETY - MESSAGE PREDICTION SYSTEM")
    print("="*70 + "\n")
    
    # Initialize predictor
    predictor = MessagePredictor()
    
    # Test with sample messages
    test_messages = [
        "Hi, how are you doing?",
        "You won a prize! Click here immediately!",
        "Can we meet tomorrow at 5 PM?",
        "Share your OTP now",
        "Good morning, have a great day!",
        "Want to buy drugs? Contact me",
        "Please send me the project files",
        "Your account is blocked! Verify now!",
    ]
    
    print("Testing with sample messages:\n")
    
    for i, msg in enumerate(test_messages, 1):
        print(f"\n{'-'*70}")
        print(f"Test {i}/{len(test_messages)}")
        result = predictor.predict(msg)
        print_prediction_result(result)
    
    # Interactive mode
    print("\n" + "="*70)
    print("INTERACTIVE MODE - Test your own messages!")
    print("="*70)
    print("Type 'quit' to exit\n")
    
    while True:
        user_message = input("Enter a message to check: ").strip()
        
        if user_message.lower() in ['quit', 'exit', 'q']:
            print("\nThank you for using Child Mobile Safety System!")
            break
        
        if not user_message:
            print("Please enter a valid message\n")
            continue
        
        result = predictor.predict(user_message)
        print_prediction_result(result)
