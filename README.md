# AI Security Monitor - Spam & Threat Detector

A comprehensive system for detecting scams, threats, and inappropriate content in messages.

## How to Run

Follow these steps to get the system up and running:

### 1. Prerequisite: Python
Ensure you have Python 3.8+ installed on your system.

### 2. Install Dependencies
Open your terminal in the project directory and run:
```bash
pip install -r requirements.txt
```

### 3. Download NLP Corpora
The system uses `textblob` for advanced text analysis. Download the required data:
```bash
python -m textblob.download_corpora
```

### 4. Train the AI Model (Optional but Recommended)
To ensure the AI model is optimized for your local environment:
```bash
python train_model.py
```

### 5. Start the Server
Run the Flask application:
```bash
python app.py
```

### 6. Access the System
Once the server is running, you can access the following:
- **Main Interface:** [http://127.0.0.1:5000](http://127.0.0.1:5000)
- **Parent Dashboard:** [http://127.0.0.1:5000/dashboard](http://127.0.0.1:5000/dashboard)

## Project Structure
- `app.py`: Main Flask web server.
- `train_model.py`: Script to train the AI model on the dataset.
- `keyword_check.py`: Keyword-based detection logic.
- `predict.py`: Helper script for real-time predictions.
- `database.py`: Handles SQLite database operations for message history.
- `threat_analyzer.py`: Advanced threat classification logic.
- `static/`: Contains the frontend assets (HTML, CSS, JS).

## Testing
You can run `python reproduce_issue.py` to test the detection system against a set of predefined test cases.
