import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_file):
        self.db_file = db_file
        self.init_db()
    
    def get_connection(self):
        return sqlite3.connect(self.db_file)
    
    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                has_access INTEGER DEFAULT 0,
                join_date TEXT,
                last_used TEXT
            )
        ''')
        
        # Stats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stats (
                user_id INTEGER,
                files_zipped INTEGER DEFAULT 0,
                files_unzipped INTEGER DEFAULT 0,
                files_leeched INTEGER DEFAULT 0,
                total_size INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, user_id, username, first_name, has_access=0):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO users (user_id, username, first_name, has_access, join_date, last_used)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, username, first_name, has_access, datetime.now().isoformat(), datetime.now().isoformat()))
            
            cursor.execute('''
                INSERT OR IGNORE INTO stats (user_id)
                VALUES (?)
            ''', (user_id,))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error adding user: {e}")
            return False
        finally:
            conn.close()
    
    def check_access(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT has_access FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return bool(result[0])
        return False
    
    def grant_access(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE users SET has_access = 1 WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
    
    def revoke_access(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE users SET has_access = 0 WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
    
    def update_last_used(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE users SET last_used = ? WHERE user_id = ?', 
                      (datetime.now().isoformat(), user_id))
        conn.commit()
        conn.close()
    
    def get_all_users(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT user_id FROM users')
        users = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        return users
    
    def get_user_stats(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM stats WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'files_zipped': result[1],
                'files_unzipped': result[2],
                'files_leeched': result[3],
                'total_size': result[4]
            }
        return None
    
    def update_stats(self, user_id, operation, file_size=0):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if operation == 'zip':
            cursor.execute('UPDATE stats SET files_zipped = files_zipped + 1, total_size = total_size + ? WHERE user_id = ?',
                          (file_size, user_id))
        elif operation == 'unzip':
            cursor.execute('UPDATE stats SET files_unzipped = files_unzipped + 1, total_size = total_size + ? WHERE user_id = ?',
                          (file_size, user_id))
        elif operation == 'leech':
            cursor.execute('UPDATE stats SET files_leeched = files_leeched + 1, total_size = total_size + ? WHERE user_id = ?',
                          (file_size, user_id))
        
        conn.commit()
        conn.close()
    
    def get_total_users(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM users')
        count = cursor.fetchone()[0]
        conn.close()
        
        return count
    
    def get_total_stats(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT SUM(files_zipped), SUM(files_unzipped), SUM(files_leeched), SUM(total_size) FROM stats')
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'total_zipped': result[0] or 0,
                'total_unzipped': result[1] or 0,
                'total_leeched': result[2] or 0,
                'total_size': result[3] or 0
            }
        return None
