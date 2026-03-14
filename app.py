"""
Flask Web API for Child Mobile Safety System
Advanced v3.0 - Enhanced with search, quarantine, export, and security headers
"""

from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
import pickle
import os
from keyword_check import check_keywords
from config import Config
from database import SafetyDatabase
from threat_analyzer import ThreatAnalyzer
from alert_manager import AlertManager
from safety_scanner import classify_message
import csv
import io
import json
from datetime import datetime

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

@app.after_request
def add_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response

# Initialize Systems
print("Initializing Child Mobile Safety System components...")

# 1. Load AI Model
try:
    with open('model.pkl', 'rb') as f:
        model = pickle.load(f)
    with open('vectorizer.pkl', 'rb') as f:
        vectorizer = pickle.load(f)
    print("[OK] AI Model loaded")
except FileNotFoundError:
    print("[WARN]  Warning: Model files not found! Please run train_model.ipynb first.")
    model = None
    vectorizer = None

# 2. Initialize Helper Modules
try:
    config = Config()
    database = SafetyDatabase()
    threat_analyzer = ThreatAnalyzer(config.get_threat_categories())
    alert_manager = AlertManager(config, database)
    
    # Ensure voice upload directory exists
    VOICE_UPLOAD_DIR = os.path.join('static', 'uploads', 'voice')
    os.makedirs(VOICE_UPLOAD_DIR, exist_ok=True)
    
    print("[OK] System modules initialized")
except Exception as e:
    print(f"[ERROR] Error initializing components: {e}")
    raise e


@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('.', 'index.html')

@app.route('/api/voice/upload', methods=['POST'])
def upload_voice():
    """
    Handle voice recording upload and analysis
    """
    try:
        # Audio file is optional for text-only analysis if transcription is fast
        audio_file = request.files.get('file')
        transcribed_text = request.form.get('text', '').strip()
        
        if not transcribed_text:
            return jsonify({'error': 'No transcript provided', 'status': 'error'}), 400
            
        if audio_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"voice_{timestamp}.webm"
            file_path = os.path.join(VOICE_UPLOAD_DIR, filename)
            audio_file.save(file_path)
            audio_url = f"/static/uploads/voice/{filename}"
        else:
            audio_url = None
        
        # Analyze the transcribed text
        keyword_unsafe, matched_keywords = check_keywords(transcribed_text)
        
        if model is not None and vectorizer is not None:
            message_tfidf = vectorizer.transform([transcribed_text])
            ai_prediction = model.predict(message_tfidf)[0]
            confidence = max(model.predict_proba(message_tfidf)[0]) * 100
        else:
            ai_prediction = 'safe'
            confidence = 0.0
            print("[WARN] Model/Vectorizer not loaded. Relying on keyword check.")
        
        analysis_result = threat_analyzer.analyze(
            message=transcribed_text,
            ai_prediction=ai_prediction.upper(),
            ai_confidence=confidence,
            matched_keywords=matched_keywords if keyword_unsafe else []
        )
        
        is_unsafe = (keyword_unsafe or ai_prediction == 'unsafe')
        final_decision = 'UNSAFE' if is_unsafe else 'SAFE'
        
        if final_decision == 'SAFE':
            analysis_result['severity'] = 'safe'
            analysis_result['threat_category'] = 'none'
            
        full_result = {
            'message': transcribed_text,
            'final_decision': final_decision,
            'ai_prediction': ai_prediction.upper(),
            'ai_confidence': round(confidence, 2),
            'keyword_check': 'UNSAFE' if keyword_unsafe else 'SAFE',
            'matched_keywords': matched_keywords if keyword_unsafe else [],
            'severity': analysis_result['severity'],
            'threat_category': analysis_result['threat_category'],
            'risk_score': analysis_result['risk_score'],
            'sentiment': analysis_result['sentiment'],
            'safety_classification': classify_message(transcribed_text),
            'reason': threat_analyzer.get_threat_description(analysis_result['threat_category']) if is_unsafe else "Voice message appears safe",
            'audio_path': audio_url,
            'source': request.form.get('source', 'voice_guardian')
        }
        
        # Save to Database
        message_id = database.save_message(full_result)
        full_result['id'] = message_id
        
        # Handle Alerts
        alert_status = {'triggered': False}
        if final_decision == 'UNSAFE':
            print(f"[ALERT] Unsafe content detected in voice input: \"{transcribed_text}\"")
            # Send alerts immediately, bypassing throttle for voice
            alert_results = alert_manager.send_alerts(message_id, full_result, bypass_throttle=True)
            alert_status = {
                'triggered': True,
                'email_sent': len(alert_results['email_sent']) > 0,
                'details': alert_results
            }
            if alert_status['email_sent']:
                print(f"[SUCCESS] Immediate email alert sent to parents")
            else:
                print(f"[WARN] Email alert failed or no parents configured for email")
            
        full_result['alert_status'] = alert_status
        full_result['status'] = 'success'
        
        return jsonify(full_result)
        
    except Exception as e:
        print(f"[ERROR] Voice upload failed: {e}")
        return jsonify({'error': str(e), 'status': 'error'}), 500


@app.route('/dashboard')
def dashboard():
    """Serve the parent dashboard"""
    return send_from_directory('.', 'dashboard.html')


@app.route('/api/analyze', methods=['POST'])
def analyze_message():
    """
    Detailed message analysis endpoint
    """
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({'error': 'No message provided', 'status': 'error'}), 400
        
        if model is None or vectorizer is None:
            return jsonify({'error': 'Model not loaded', 'status': 'error'}), 500
        
        # Step 1: Base Analysis (AI + Keywords)
        keyword_unsafe, matched_keywords = check_keywords(message)
        
        message_tfidf = vectorizer.transform([message])
        ai_prediction = model.predict(message_tfidf)[0]
        confidence = max(model.predict_proba(message_tfidf)[0]) * 100
        
        # Step 2: Advanced Threat Analysis
        analysis_result = threat_analyzer.analyze(
            message=message,
            ai_prediction=ai_prediction.upper(),
            ai_confidence=confidence,
            matched_keywords=matched_keywords if keyword_unsafe else []
        )
        
        # Determine Final Decision
        # If either system flags it, treat as potentially unsafe
        is_unsafe = (keyword_unsafe or ai_prediction == 'unsafe')
        final_decision = 'UNSAFE' if is_unsafe else 'SAFE'
        
        # If safe, override severity/threat to neutral
        if final_decision == 'SAFE':
            analysis_result['severity'] = 'safe'
            analysis_result['threat_category'] = 'none'
        
        # Construct full result
        full_result = {
            'message': message,
            'final_decision': final_decision,
            'ai_prediction': ai_prediction.upper(),
            'ai_confidence': round(confidence, 2),
            'keyword_check': 'UNSAFE' if keyword_unsafe else 'SAFE',
            'matched_keywords': matched_keywords if keyword_unsafe else [],
            'severity': analysis_result['severity'],
            'threat_category': analysis_result['threat_category'],
            'risk_score': analysis_result['risk_score'],
            'sentiment': analysis_result['sentiment'],
            'safety_classification': classify_message(message), # User's requested classification
            'reason': threat_analyzer.get_threat_description(analysis_result['threat_category']) if is_unsafe else "Message appears safe",
            'source': data.get('source', 'text_scanner')
        }
        
        # Step 3: Save to Database
        message_id = database.save_message(full_result)
        full_result['id'] = message_id
        
        # Step 4: Handle Alerts
        alert_status = {'triggered': False, 'details': {}}
        
        if final_decision == 'UNSAFE':
            # Check if auto-alert is enabled
            msg_severity = full_result['severity']
            
            # Send alerts via manager
            alert_results = alert_manager.send_alerts(message_id, full_result)
            
            alert_status = {
                'triggered': True,
                'email_sent': len(alert_results['email_sent']) > 0,
                'sms_sent': len(alert_results['sms_sent']) > 0,
                'details': alert_results
            }
        
        full_result['alert_status'] = alert_status
        full_result['status'] = 'success'
        
        return jsonify(full_result)

    except Exception as e:
        print(f"Error in analysis: {e}")
        return jsonify({'error': str(e), 'status': 'error'}), 500


@app.route('/api/analyze/bulk', methods=['POST'])
def analyze_bulk():
    """
    Bulk message analysis from CSV file
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file part', 'status': 'error'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file', 'status': 'error'}), 400
        
        if not file.filename.endswith('.csv'):
            return jsonify({'error': 'Only CSV files are supported', 'status': 'error'}), 400

        # Read CSV content
        stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
        csv_reader = csv.DictReader(stream)
        
        results = []
        total_processed = 0
        threats_found = 0
        alerts_sent = 0

        if model is None or vectorizer is None:
            return jsonify({'error': 'Model not loaded', 'status': 'error'}), 500

        for row in csv_reader:
            # Look for 'message' or 'text' column
            message = row.get('message') or row.get('text') or row.get('content')
            if not message:
                continue
            
            message = message.strip()
            total_processed += 1
            
            # Step 1: Base Analysis
            keyword_unsafe, matched_keywords = check_keywords(message)
            message_tfidf = vectorizer.transform([message])
            ai_prediction = model.predict(message_tfidf)[0]
            confidence = max(model.predict_proba(message_tfidf)[0]) * 100
            
            # Step 2: Advanced Threat Analysis
            analysis_result = threat_analyzer.analyze(
                message=message,
                ai_prediction=ai_prediction.upper(),
                ai_confidence=confidence,
                matched_keywords=matched_keywords if keyword_unsafe else []
            )
            
            is_unsafe = (keyword_unsafe or ai_prediction == 'unsafe')
            final_decision = 'UNSAFE' if is_unsafe else 'SAFE'
            
            if final_decision == 'SAFE':
                analysis_result['severity'] = 'safe'
                analysis_result['threat_category'] = 'none'
            
            full_result = {
                'message': message,
                'final_decision': final_decision,
                'ai_prediction': ai_prediction.upper(),
                'severity': analysis_result['severity'],
                'threat_category': analysis_result['threat_category'],
                'risk_score': analysis_result['risk_score']
            }
            
            # Step 3: Save to Database
            message_id = database.save_message({**full_result, 'ai_confidence': confidence, 'matched_keywords': matched_keywords, 'sentiment': analysis_result['sentiment'], 'keyword_check': 'UNSAFE' if keyword_unsafe else 'SAFE'})
            
            # Step 4: Handle Alerts
            if final_decision == 'UNSAFE':
                threats_found += 1
                alert_results = alert_manager.send_alerts(message_id, {**full_result, 'id': message_id})
                if alert_results['email_sent'] or alert_results['sms_sent']:
                    alerts_sent += 1
            
            results.append(full_result)

        return jsonify({
            'status': 'success',
            'summary': {
                'total_processed': total_processed,
                'threats_found': threats_found,
                'alerts_sent': alerts_sent
            },
            'results': results[:10]  # Return first 10 for preview
        })

    except Exception as e:
        print(f"Error in bulk analysis: {e}")
        return jsonify({'error': str(e), 'status': 'error'}), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get message history"""
    try:
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        messages = database.get_message_history(limit, offset)
        return jsonify({
            'status': 'success', 
            'data': [dict(m) for m in messages]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get alert history"""
    try:
        limit = int(request.args.get('limit', 50))
        alerts = database.get_alerts(limit)
        return jsonify({
            'status': 'success', 
            'data': [dict(a) for a in alerts]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        stats = database.get_statistics()
        stats['system_status'] = 'operational' if (model and vectorizer) else 'model_not_loaded'
        return jsonify({'status': 'success', 'data': stats})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/acknowledge', methods=['POST'])
def acknowledge_alert():
    """Acknowledge an alert"""
    try:
        data = request.get_json()
        alert_id = data.get('alert_id')
        if not alert_id:
            return jsonify({'error': 'Missing alert_id'}), 400
            
        database.acknowledge_alert(alert_id)
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/config', methods=['GET', 'POST'])
def manage_config():
    """Get or update configuration"""
    if request.method == 'GET':
        # Return safe config (no passwords)
        cfg = config.config.copy()
        if 'email' in cfg:
            cfg['email'] = {k: v for k, v in cfg['email'].items() if 'password' not in k}
        return jsonify({'status': 'success', 'data': cfg})
    
    if request.method == 'POST':
        try:
            new_config = request.get_json()
            # Update specific sections
            if 'alert_settings' in new_config:
                config.config['alert_settings'].update(new_config['alert_settings'])
            if 'parents' in new_config:
                config.config['parents'] = new_config['parents']
            config.save_config()
            return jsonify({'status': 'success'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500


@app.route('/api/test-alert', methods=['POST'])
def test_alert():
    """Send a test alert to verify configuration"""
    try:
        success = alert_manager.send_test_alert()
        if success:
            return jsonify({'status': 'success', 'message': 'Test alert sent successfully!'})
        else:
            return jsonify({'status': 'error', 'message': 'Failed to send test alert. Check configuration.'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/search', methods=['GET'])
def search_messages():
    """Search message history by keyword"""
    try:
        query = request.args.get('q', '').strip()
        limit = int(request.args.get('limit', 50))
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        conn = database.get_connection()
        conn.row_factory = __import__('sqlite3').Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM messages
            WHERE message_text LIKE ? OR threat_category LIKE ?
            ORDER BY timestamp DESC LIMIT ?
        ''', (f'%{query}%', f'%{query}%', limit))
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        for r in rows:
            if isinstance(r.get('matched_keywords'), str):
                r['matched_keywords'] = json.loads(r['matched_keywords'])
        return jsonify({'status': 'success', 'data': rows, 'count': len(rows)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/quarantine', methods=['GET'])
def get_quarantine():
    """Get quarantined (unsafe) messages"""
    try:
        limit = int(request.args.get('limit', 50))
        conn = database.get_connection()
        conn.row_factory = __import__('sqlite3').Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM messages WHERE final_decision = 'UNSAFE'
            ORDER BY timestamp DESC LIMIT ?
        ''', (limit,))
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        for r in rows:
            if isinstance(r.get('matched_keywords'), str):
                r['matched_keywords'] = json.loads(r['matched_keywords'])
        return jsonify({'status': 'success', 'data': rows})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/export', methods=['GET'])
def export_csv():
    """Export message history as CSV download"""
    try:
        messages = database.get_message_history(limit=10000)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['ID','Timestamp','Message','Decision','AI Prediction','Confidence','Severity','Category','Risk Score','Keywords'])
        for m in messages:
            writer.writerow([
                m.get('id'), m.get('timestamp'), m.get('message_text'),
                m.get('final_decision'), m.get('ai_prediction'), m.get('ai_confidence'),
                m.get('severity'), m.get('threat_category'), m.get('risk_score'),
                ','.join(m.get('matched_keywords', []))
            ])
        output.seek(0)
        filename = f"safetyguard_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename={filename}'}
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats/advanced', methods=['GET'])
def get_advanced_stats():
    """Get advanced statistics including hourly breakdown"""
    try:
        conn = database.get_connection()
        cursor = conn.cursor()
        # Hourly distribution
        cursor.execute('''
            SELECT strftime('%H', timestamp) as hour, COUNT(*) as count
            FROM messages GROUP BY hour ORDER BY hour
        ''')
        hourly = [{'hour': int(r[0]), 'count': r[1]} for r in cursor.fetchall()]
        # Top keywords
        cursor.execute('SELECT matched_keywords FROM messages WHERE matched_keywords != "[]"')
        all_kw = []
        for row in cursor.fetchall():
            try: all_kw.extend(json.loads(row[0]))
            except: pass
        from collections import Counter
        top_keywords = dict(Counter(all_kw).most_common(10))
        # Average risk score
        cursor.execute('SELECT AVG(risk_score) FROM messages WHERE final_decision = "UNSAFE"')
        avg_risk = cursor.fetchone()[0] or 0
        conn.close()
        base_stats = database.get_statistics()
        base_stats['hourly_distribution'] = hourly
        base_stats['top_keywords'] = top_keywords
        base_stats['avg_risk_score'] = round(avg_risk, 1)
        return jsonify({'status': 'success', 'data': base_stats})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("\n" + "="*70)
    print("CHILD MOBILE SAFETY - ADVANCED SERVER v3.0")
    print("="*70)
    print("\n[START] Server starting...")
    print("   • Main Interface:    http://127.0.0.1:5000")
    print("   • Parent Dashboard:  http://127.0.0.1:5000/dashboard")
    print("   • API Search:        http://127.0.0.1:5000/api/search?q=keyword")
    print("   • Export CSV:        http://127.0.0.1:5000/api/export")
    print("\nPress Ctrl+C to stop the server")
    print("="*70 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)