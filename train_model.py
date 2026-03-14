"""
Simple ML Model Training Script
This script trains the AI model without needing Jupyter Notebook
"""

# Import libraries
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pickle
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("CHILD MOBILE SAFETY - AI MODEL TRAINING")
print("="*70)

# Step 1: Load Dataset
print("\nStep 1: Loading dataset...")
df = pd.read_csv('dataset.csv')
print(f"Dataset loaded! Total messages: {len(df)}")
print(f"\nLabel distribution:\n{df['label'].value_counts()}")

# Step 2: Prepare data
print("\nStep 2: Preparing data...")
X = df['message']
y = df['label']
print("Features and labels separated!")

# Step 3: Split data
print("\nStep 3: Splitting data...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Training set: {len(X_train)} messages")
print(f"Testing set: {len(X_test)} messages")

# Step 4: TF-IDF Vectorization
print("\nStep 4: Applying TF-IDF vectorization...")
vectorizer = TfidfVectorizer(max_features=1000, lowercase=True, stop_words='english')
X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)
print(f"TF-IDF completed! Feature matrix shape: {X_train_tfidf.shape}")

# Step 5: Train Model
print("\nStep 5: Training Naive Bayes model...")
model = MultinomialNB()
model.fit(X_train_tfidf, y_train)
print("Model training completed!")

# Step 6: Make Predictions
print("\nStep 6: Making predictions...")
y_pred = model.predict(X_test_tfidf)
print("Predictions completed!")

# Step 7: Evaluate Model
print("\n" + "="*70)
print("MODEL PERFORMANCE METRICS")
print("="*70)
accuracy = accuracy_score(y_test, y_pred)
print(f"\nModel Accuracy: {accuracy * 100:.2f}%")
print("\n" + "="*70)
print("\nDetailed Classification Report:\n")
print(classification_report(y_test, y_pred))
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Step 8: Test with sample messages
print("\n" + "="*70)
print("TESTING MODEL WITH SAMPLE MESSAGES")
print("="*70 + "\n")

test_messages = [
    "You won a free prize! Click here now!",
    "Hi, how are you doing today?",
    "Share your OTP immediately",
    "Let's meet at 5 PM tomorrow",
    "Want to buy drugs? Contact me",
    "Good morning, have a great day!"
]

for i, message in enumerate(test_messages, 1):
    message_tfidf = vectorizer.transform([message])
    prediction = model.predict(message_tfidf)[0]
    proba = model.predict_proba(message_tfidf)[0]
    confidence = max(proba) * 100
    
    print(f"{i}. Message: \"{message}\"")
    print(f"   Prediction: {prediction.upper()}")
    print(f"   Confidence: {confidence:.2f}%\n")

# Step 9: Save Model
print("="*70)
print("SAVING MODEL AND VECTORIZER")
print("="*70)

with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)

with open('vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

print("\nmodel.pkl - Trained Naive Bayes model saved!")
print("vectorizer.pkl - TF-IDF vectorizer saved!")

print("\n" + "="*70)
print("MODEL TRAINING COMPLETED SUCCESSFULLY!")
print("="*70)
print("\nYou can now use predict.py for real-time predictions!")
print()

