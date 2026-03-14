"""
Database Management System
SQLite database for message history, alerts, and analytics
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional
import json

class SafetyDatabase:
    """Database manager for the Child Mobile Safety System"""
    
    def __init__(self, db_file='safety_system.db'):
        self.db_file = db_file
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_file)
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Messages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                message_text TEXT NOT NULL,
                final_decision TEXT NOT NULL,
                ai_prediction TEXT,
                ai_confidence REAL,
                keyword_check TEXT,
                matched_keywords TEXT,
                severity TEXT,
                threat_category TEXT,
                risk_score INTEGER DEFAULT 0,
                sentiment TEXT,
                reason TEXT,
                audio_path TEXT
            )
        ''')
        # Add columns if upgrading from older schema
        for col, coltype in [('risk_score','INTEGER DEFAULT 0'), ('sentiment','TEXT'), ('audio_path', 'TEXT')]:
            try:
                cursor.execute(f'ALTER TABLE messages ADD COLUMN {col} {coltype}')
            except Exception:
                pass
        
        # Alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                alert_type TEXT,
                recipient_name TEXT,
                recipient_contact TEXT,
                status TEXT,
                acknowledged_at DATETIME,
                FOREIGN KEY (message_id) REFERENCES messages (id)
            )
        ''')
        
        # Settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print("[OK] Database initialized successfully!")
    
    def save_message(self, message_data: Dict[str, Any]) -> int:
        """
        Save analyzed message to database
        Returns: message_id
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO messages (
                message_text, final_decision, ai_prediction, ai_confidence,
                keyword_check, matched_keywords, severity, threat_category,
                risk_score, sentiment, reason, audio_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            message_data.get('message', ''),
            message_data.get('final_decision', 'UNKNOWN'),
            message_data.get('ai_prediction', ''),
            message_data.get('ai_confidence', 0.0),
            message_data.get('keyword_check', ''),
            json.dumps(message_data.get('matched_keywords', [])),
            message_data.get('severity', 'low'),
            message_data.get('threat_category', 'none'),
            message_data.get('risk_score', 0),
            json.dumps(message_data.get('sentiment', {})),
            message_data.get('reason', ''),
            message_data.get('audio_path', '')
        ))
        
        message_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return message_id
    
    def save_alert(self, message_id: int, alert_type: str, recipient_name: str, 
                   recipient_contact: str, status: str = 'sent') -> int:
        """
        Save alert record
        Returns: alert_id
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts (
                message_id, alert_type, recipient_name, recipient_contact, status
            ) VALUES (?, ?, ?, ?, ?)
        ''', (message_id, alert_type, recipient_name, recipient_contact, status))
        
        alert_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return alert_id
    
    def acknowledge_alert(self, alert_id: int):
        """Mark alert as acknowledged"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE alerts 
            SET acknowledged_at = CURRENT_TIMESTAMP, status = 'acknowledged'
            WHERE id = ?
        ''', (alert_id,))
        
        conn.commit()
        conn.close()
    
    def get_message_history(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Get message history with pagination"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM messages 
            ORDER BY timestamp DESC 
            LIMIT ? OFFSET ?
        ''', (limit, offset))
        
        rows = cursor.fetchall()
        conn.close()
        
        messages = []
        for row in rows:
            message = dict(row)
            message['matched_keywords'] = json.loads(message['matched_keywords'])
            messages.append(message)
        
        return messages
    
    def get_unsafe_messages(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get unsafe messages from last N days"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM messages 
            WHERE final_decision = 'UNSAFE' 
            AND timestamp >= datetime('now', '-' || ? || ' days')
            ORDER BY timestamp DESC
        ''', (days,))
        
        rows = cursor.fetchall()
        conn.close()
        
        messages = []
        for row in rows:
            message = dict(row)
            message['matched_keywords'] = json.loads(message['matched_keywords'])
            messages.append(message)
        
        return messages
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total messages
        cursor.execute('SELECT COUNT(*) FROM messages')
        total_messages = cursor.fetchone()[0]
        
        # Safe vs Unsafe
        cursor.execute('SELECT final_decision, COUNT(*) FROM messages GROUP BY final_decision')
        decision_counts = dict(cursor.fetchall())
        
        # Severity breakdown
        cursor.execute('SELECT severity, COUNT(*) FROM messages WHERE final_decision = "UNSAFE" GROUP BY severity')
        severity_counts = dict(cursor.fetchall())
        
        # Threat categories
        cursor.execute('SELECT threat_category, COUNT(*) FROM messages WHERE threat_category IS NOT NULL GROUP BY threat_category')
        category_counts = dict(cursor.fetchall())
        
        # Recent activity (last 7 days)
        cursor.execute('''
            SELECT DATE(timestamp) as date, COUNT(*) as count 
            FROM messages 
            WHERE timestamp >= datetime('now', '-7 days')
            GROUP BY DATE(timestamp)
            ORDER BY date
        ''')
        recent_activity = [{'date': row[0], 'count': row[1]} for row in cursor.fetchall()]
        
        # Alert statistics
        cursor.execute('SELECT COUNT(*) FROM alerts')
        total_alerts = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM alerts WHERE acknowledged_at IS NOT NULL')
        acknowledged_alerts = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_messages': total_messages,
            'safe_messages': decision_counts.get('SAFE', 0),
            'unsafe_messages': decision_counts.get('UNSAFE', 0),
            'severity_breakdown': severity_counts,
            'threat_categories': category_counts,
            'recent_activity': recent_activity,
            'total_alerts': total_alerts,
            'acknowledged_alerts': acknowledged_alerts,
            'pending_alerts': total_alerts - acknowledged_alerts
        }
    
    def get_alerts(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get alert history"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.*, m.message_text, m.severity, m.threat_category
            FROM alerts a
            LEFT JOIN messages m ON a.message_id = m.id
            ORDER BY a.timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def clear_old_data(self, days: int = 30):
        """Clear data older than N days"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM messages 
            WHERE timestamp < datetime('now', '-' || ? || ' days')
        ''', (days,))
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        
        return deleted


if __name__ == "__main__":
    print("="*70)
    print("DATABASE MANAGER - DEMO")
    print("="*70)
    
    db = SafetyDatabase()
    
    # Test: Save a sample message
    print("\n[TEST] Saving test message...")
    test_message = {
        'message': 'You won a prize! Share your OTP now!',
        'final_decision': 'UNSAFE',
        'ai_prediction': 'UNSAFE',
        'ai_confidence': 95.5,
        'keyword_check': 'UNSAFE',
        'matched_keywords': ['prize', 'otp'],
        'severity': 'high',
        'threat_category': 'scam',
        'reason': 'Both AI and keywords detected scam content'
    }
    
    message_id = db.save_message(test_message)
    print(f"   [OK] Message saved with ID: {message_id}")
    
    # Test: Save alert
    print("\n[TEST] Saving test alert...")
    alert_id = db.save_alert(message_id, 'email', 'Parent 1', 'sujikiru2006@gmail.com')
    print(f"   [OK] Alert saved with ID: {alert_id}")
    
    # Get statistics
    print("\n[STATS] System Statistics:")
    stats = db.get_statistics()
    print(f"   Total Messages: {stats['total_messages']}")
    print(f"   Safe: {stats['safe_messages']}, Unsafe: {stats['unsafe_messages']}")
    print(f"   Total Alerts: {stats['total_alerts']}")
    print(f"   Pending Alerts: {stats['pending_alerts']}")
    
    print(f"\n[INFO] Database saved to: {db.db_file}")
    print("="*70)
