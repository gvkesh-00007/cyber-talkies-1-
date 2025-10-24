import sqlite3
from datetime import datetime

class ComplaintDatabase:
    def __init__(self, db_name='complaints.db'):
        self.db_name = db_name
        self.init_db()
    
    def init_db(self):
        """Initialize SQLite database with all required tables"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Complaints table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS complaints (
                complaint_id TEXT PRIMARY KEY,
                phone_number TEXT NOT NULL,
                name TEXT,
                address TEXT,
                id_proof_path TEXT,
                detailed_description TEXT,
                num_transactions INTEGER,
                transaction_id_sender TEXT,
                transaction_id_receiver TEXT,
                ifsc_code TEXT,
                timestamp TEXT,
                suspect_name TEXT,
                suspect_social_media TEXT,
                suspect_phone TEXT,
                suspect_email TEXT,
                suspect_bank_account TEXT,
                suspect_website TEXT,
                suspect_other_details TEXT,
                pdf_path TEXT,
                created_at TEXT,
                status TEXT DEFAULT 'pending'
            )
        ''')
        
        # User session table for conversation state
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                phone_number TEXT PRIMARY KEY,
                current_state TEXT,
                temp_data TEXT,
                last_updated TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_complaint(self, complaint_data):
        """Save complaint to database"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        complaint_id = f"CC{datetime.now().strftime('%Y%m%d%H%M%S')}"
        complaint_data['complaint_id'] = complaint_id
        complaint_data['created_at'] = datetime.now().isoformat()
        
        columns = ', '.join(complaint_data.keys())
        placeholders = ', '.join(['?' for _ in complaint_data])
        
        cursor.execute(
            f"INSERT INTO complaints ({columns}) VALUES ({placeholders})",
            list(complaint_data.values())
        )
        
        conn.commit()
        conn.close()
        return complaint_id
    
    def get_session(self, phone_number):
        """Get user session data"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT current_state, temp_data FROM user_sessions WHERE phone_number = ?",
            (phone_number,)
        )
        result = cursor.fetchone()
        conn.close()
        return result if result else ('start', '{}')
    
    def update_session(self, phone_number, state, temp_data):
        """Update user session"""
        import json
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_sessions (phone_number, current_state, temp_data, last_updated)
            VALUES (?, ?, ?, ?)
        ''', (phone_number, state, json.dumps(temp_data), datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
