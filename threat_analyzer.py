"""
Threat Analyzer - Advanced Detection System
Categorizes threats, calculates severity, and performs sentiment analysis
"""

from typing import Dict, List, Any, Tuple
from textblob import TextBlob
import re

class ThreatAnalyzer:
    """Advanced threat detection and categorization"""
    
    def __init__(self, threat_categories: Dict[str, List[str]] = None):
        """
        Initialize threat analyzer
        
        Args:
            threat_categories: Dictionary of category -> keywords
        """
        self.threat_categories = threat_categories or {
            "scam": [
                "prize", "won", "winner", "otp", "verify", "account", "suspended",
                "urgent", "click", "link", "congratulations", "claim", "lottery",
                "bank", "password", "credit card", "ssn", "social security",
                "you have won", "lucky winner", "jackpot", "million dollars",
                "crore rupees", "free money", "claim your prize", "you are selected",
                "aadhaar", "pan card", "debit card", "cvv", "expiry date",
                "government refund", "tax refund", "irs refund", "wire transfer",
                "western union", "moneygram", "send cash", "pay now",
                "overdue payment", "account details", "share your details"
            ],

            "inappropriate": [
                "drugs", "weed", "cocaine", "alcohol", "beer", "vodka",
                "violence", "weapon", "gun", "knife", "fight", "kill",
                "porn", "sex", "nude", "naked", "marijuana", "heroin",
                "ecstasy", "mdma", "meth", "crack", "lsd", "pills",
                "drug deal", "buy drugs", "sell drugs", "dealer",
                "get high", "smoke weed", "overdose", "shooting up",
                "explicit", "erotic", "nudes", "strip", "hookup",
                "escort", "xxx", "adult content", "x-rated", "nsfw",
                "hot girls", "send nudes", "adult video", "fetish",
                "whiskey", "liquor", "booze", "vodka"
            ],

            "bullying": [
                "hate", "stupid", "idiot", "ugly", "loser", "dumb", "fat",
                "worthless", "nobody likes", "kill yourself", "kys", "die", "freak",
                "moron", "retard", "pathetic", "you are trash", "go away",
                "i hate you", "you are useless", "you are nothing", "you suck",
                "get lost", "drop dead", "you are a joke", "no one cares",
                "crybaby", "weirdo", "dork", "lame", "you will regret",
                "i will hurt you", "watch your back", "you are dead",
                "you are finished", "nobody will miss you", "freak show",
                "ugly pig", "fat cow", "geek loser"
            ],

            "grooming": [
                "secret", "don't tell", "meet alone", "meet me", "alone", "private",
                "our little secret", "just between us", "no one should know",
                "send pics", "send photos", "webcam", "snap me", "dm me",
                "i like you more than a friend", "you are so mature for your age",
                "are you home alone", "what are you wearing",
                "send me a selfie", "video call me", "i will give you gifts",
                "i will buy you things", "you are special to me",
                "let us keep this between us", "do not tell your parents",
                "your parents would not understand", "meet me tonight",
                "come alone", "i will pick you up", "sneak out",
                "come to my place", "your address", "where do you live"
            ],

            "financial": [
                "money", "cash", "pay", "venmo", "paypal", "zelle",
                "gift card", "bitcoin", "crypto", "investment",
                "earn from home", "make money fast", "get rich quick",
                "passive income", "work from home earn", "easy money",
                "double your money", "guaranteed returns", "investment opportunity",
                "earn lakhs", "50000 per day", "no experience needed",
                "send money now", "urgent payment", "bank transfer",
                "wire transfer", "western union", "moneygram"
            ],

            "phishing": [
                "verify account", "confirm identity", "update information",
                "click here", "reset password", "unusual activity", "locked account",
                "account blocked", "security alert", "unauthorized access",
                "your account has been compromised", "verify your email",
                "confirm your number", "your password has expired",
                "click to confirm", "re-enter your details",
                "your session has expired", "login now", "update your info",
                "reactivate account", "security breach", "unusual login",
                "act now", "expires today", "limited time offer",
                "free gift link", "claim here", "tinyurl", "bit.ly"
            ],

            "self_harm": [
                "cut myself", "hurt myself", "end my life", "want to die",
                "no reason to live", "better off dead", "self harm",
                "suicide method", "how to kill myself", "goodbye forever",
                "last message", "nobody will miss me", "i am going to hurt myself",
                "suicide note", "this is my last message"
            ],

            "threats": [
                "i will kill you", "i will hurt you", "i will beat you",
                "you are going to pay", "i know where you live",
                "you will suffer", "i will destroy you",
                "bomb", "shoot", "stab", "attack", "assault",
                "murder", "kidnap", "abduct", "threaten",
                "blackmail", "extort", "ransom", "i will expose you"
            ]
        }
    
    def analyze(self, message: str, ai_prediction: str, ai_confidence: float,
                matched_keywords: List[str]) -> Dict[str, Any]:
        """
        Comprehensive threat analysis
        
        Returns:
            Dictionary with threat_category, severity, sentiment, and risk_score
        """
        # Categorize threat
        threat_category = self.categorize_threat(matched_keywords, message)
        
        # Calculate severity
        severity = self.calculate_severity(ai_prediction, ai_confidence, 
                                           matched_keywords, threat_category)
        
        # Sentiment analysis
        sentiment = self.analyze_sentiment(message)
        
        # Calculate overall risk score
        risk_score = self.calculate_risk_score(ai_confidence, len(matched_keywords),
                                               severity, sentiment, threat_category)
        
        return {
            'threat_category': threat_category,
            'severity': severity,
            'sentiment': sentiment,
            'risk_score': risk_score,
            'analysis_details': {
                'keyword_count': len(matched_keywords),
                'ai_confidence': ai_confidence,
                'sentiment_polarity': sentiment['polarity'],
                'category_match': threat_category != 'unknown'
            }
        }
    
    def categorize_threat(self, matched_keywords: List[str], message: str) -> str:
        """
        Categorize the type of threat based on keywords and content
        
        Returns:
            Category name (scam, inappropriate, bullying, grooming, etc.)
        """
        message_lower = message.lower()
        category_scores = {}
        
        # Score each category based on keyword matches
        for category, keywords in self.threat_categories.items():
            score = 0
            for keyword in keywords:
                # Check in matched keywords
                if keyword in [k.lower() for k in matched_keywords]:
                    score += 2
                # Check in full message
                if keyword in message_lower:
                    score += 1
            
            if score > 0:
                category_scores[category] = score
        
        # Return category with highest score
        if category_scores:
            return max(category_scores, key=category_scores.get)
        
        return 'unknown'
    
    def calculate_severity(self, ai_prediction: str, ai_confidence: float,
                          matched_keywords: List[str], threat_category: str) -> str:
        """
        Calculate severity level: low, medium, high, critical
        
        Based on:
        - AI confidence
        - Number of matched keywords
        - Threat category
        """
        # Critical threats (always high severity)
        critical_categories = ['grooming', 'phishing']
        if threat_category in critical_categories:
            return 'critical'
        
        # High-risk categories
        high_risk_categories = ['scam', 'inappropriate']
        
        # Calculate base severity from AI confidence
        if ai_confidence >= 95:
            base_severity = 'critical'
        elif ai_confidence >= 85:
            base_severity = 'high'
        elif ai_confidence >= 75:
            base_severity = 'medium'
        else:
            base_severity = 'low'
        
        # Adjust based on keyword count
        keyword_count = len(matched_keywords)
        if keyword_count >= 5:
            severity_boost = 2
        elif keyword_count >= 3:
            severity_boost = 1
        else:
            severity_boost = 0
        
        # Adjust based on category
        if threat_category in high_risk_categories:
            severity_boost += 1
        
        # Apply boosts
        severity_levels = ['low', 'medium', 'high', 'critical']
        current_index = severity_levels.index(base_severity)
        new_index = min(current_index + severity_boost, len(severity_levels) - 1)
        
        return severity_levels[new_index]
    
    def analyze_sentiment(self, message: str) -> Dict[str, Any]:
        """
        Analyze sentiment of the message
        
        Returns:
            Dictionary with polarity, subjectivity, and classification
        """
        try:
            blob = TextBlob(message)
            polarity = blob.sentiment.polarity  # -1 to 1
            subjectivity = blob.sentiment.subjectivity  # 0 to 1
            
            # Classify sentiment
            if polarity > 0.1:
                classification = 'positive'
            elif polarity < -0.1:
                classification = 'negative'
            else:
                classification = 'neutral'
            
            return {
                'polarity': round(polarity, 3),
                'subjectivity': round(subjectivity, 3),
                'classification': classification
            }
        except Exception as e:
            return {
                'polarity': 0,
                'subjectivity': 0,
                'classification': 'neutral',
                'error': str(e)
            }
    
    def calculate_risk_score(self, ai_confidence: float, keyword_count: int,
                            severity: str, sentiment: Dict[str, Any],
                            threat_category: str) -> int:
        """
        Calculate overall risk score (0-100)
        
        Higher score = more dangerous
        """
        score = 0
        
        # AI confidence contribution (0-40 points)
        score += (ai_confidence / 100) * 40
        
        # Keyword count contribution (0-20 points)
        score += min(keyword_count * 4, 20)
        
        # Severity contribution (0-25 points)
        severity_points = {
            'low': 5,
            'medium': 12,
            'high': 20,
            'critical': 25
        }
        score += severity_points.get(severity, 0)
        
        # Category contribution (0-10 points)
        high_risk_categories = ['grooming', 'phishing', 'scam']
        if threat_category in high_risk_categories:
            score += 10
        elif threat_category != 'unknown':
            score += 5
        
        # Sentiment contribution (0-5 points)
        # Negative sentiment in unsafe messages is more concerning
        if sentiment['classification'] == 'negative':
            score += 5
        
        return min(int(score), 100)
    
    def get_threat_description(self, threat_category: str) -> str:
        """Get human-readable description of threat category"""
        descriptions = {
            'scam': 'Potential scam or fraud attempt',
            'inappropriate': 'Inappropriate or explicit content',
            'bullying': 'Cyberbullying or harassment',
            'grooming': 'Potential grooming or predatory behavior',
            'financial': 'Financial fraud or money request',
            'phishing': 'Phishing or identity theft attempt',
            'unknown': 'Unspecified threat detected'
        }
        return descriptions.get(threat_category, 'Unknown threat type')


if __name__ == "__main__":
    print("="*70)
    print("THREAT ANALYZER - DEMO")
    print("="*70)
    
    analyzer = ThreatAnalyzer()
    
    # Test cases
    test_cases = [
        {
            'message': 'You won a prize! Share your OTP and bank details now!',
            'ai_prediction': 'UNSAFE',
            'ai_confidence': 96.5,
            'matched_keywords': ['prize', 'otp', 'bank']
        },
        {
            'message': 'Hey loser, nobody likes you. You are so stupid!',
            'ai_prediction': 'UNSAFE',
            'ai_confidence': 88.2,
            'matched_keywords': ['loser', 'stupid']
        },
        {
            'message': 'Hi, how are you doing today?',
            'ai_prediction': 'SAFE',
            'ai_confidence': 65.0,
            'matched_keywords': []
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*70}")
        print(f"Test Case {i}: {test['message'][:50]}...")
        print(f"{'='*70}")
        
        result = analyzer.analyze(
            test['message'],
            test['ai_prediction'],
            test['ai_confidence'],
            test['matched_keywords']
        )
        
        print(f"\n[TARGET] Threat Category: {result['threat_category'].upper()}")
        print(f"   Description: {analyzer.get_threat_description(result['threat_category'])}")
        print(f"\n[WARN]  Severity: {result['severity'].upper()}")
        print(f"[SCORE] Risk Score: {result['risk_score']}/100")
        print(f"\n[SENT] Sentiment Analysis:")
        print(f"   Polarity: {result['sentiment']['polarity']} ({result['sentiment']['classification']})")
        print(f"   Subjectivity: {result['sentiment']['subjectivity']}")
        print(f"\n[INFO] Analysis Details:")
        print(f"   Keywords Found: {result['analysis_details']['keyword_count']}")
        print(f"   AI Confidence: {result['analysis_details']['ai_confidence']}%")
    
    print(f"\n{'='*70}")
    print("[OK] Threat analysis demo completed!")
    print("="*70)
