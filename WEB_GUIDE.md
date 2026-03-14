# Web Interface Quick Start Guide

## Start the Web Server

1. **Open terminal in project folder**:
```powershell
cd "C:\Users\Sujith\Desktop\spam detector"
```

2. **Install Flask (if not already installed)**:
```powershell
pip install flask flask-cors
```

3. **Start the server**:
```powershell
python app.py
```

4. **Open your browser**:
Navigate to: **http://127.0.0.1:5000**

## Features

- 🎨 **Modern UI** with gradient design
- 🤖 **Real-time AI analysis** 
- 🔍 **Dual detection** (AI + Keywords)
- 📊 **Detailed results** with confidence scores
- 💡 **Example messages** to try

## How to Use

1. Type or paste a message in the text area
2. Click **"Analyze Message"** or use example buttons
3. View detailed analysis results:
   - AI prediction with confidence
   - Keyword detection
   - Final safety decision
   - Matched threat keywords (if any)

## Stopping the Server

Press `Ctrl+C` in the terminal to stop the server.

## Troubleshooting

**Server won't start?**
- Make sure model is trained: `python train_model.py`
- Check if port 5000 is available

**Can't connect from browser?**
- Verify server is running (terminal shows: "Running on http://0.0.0.0:5000")
- Try:  

## Demo for Presentation

Perfect for live demonstrations! Show:
1. Safe message → Green result
2. Scam message → Red result with keywords
3. Real-time detection speed
4. Confidence scores and AI analysis
`
