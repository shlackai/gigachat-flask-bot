# db.py
import sqlite3
import uuid
from datetime import datetime
from config import DB_NAME

def init_db():
    """Инициализация базы данных и создание таблиц."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        
        # Таблица для сообщений
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT NOT NULL,
                username TEXT,
                incoming_request_time TIMESTAMP,
                outgoing_response_time TIMESTAMP,
                request_text TEXT,
                response_text TEXT
            )
        """)
        
        # Таблица для статистики согласия
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS consent_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                decision TEXT,
                decision_time TIMESTAMP
            )
        """)
        
        conn.commit()

def save_message(username, request_text, response_text):
    """Сохранение сообщения в базу данных."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        request_id = str(uuid.uuid4())
        incoming_time = datetime.now()
        outgoing_time = datetime.now()
        
        cursor.execute("""
            INSERT INTO messages (request_id, username, incoming_request_time, outgoing_response_time, request_text, response_text)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (request_id, username, incoming_time, outgoing_time, request_text, response_text))
        
        conn.commit()
    return request_id

def save_consent_decision(username, decision):
    """Сохранение решения о согласии."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        decision_time = datetime.now()
        
        cursor.execute("""
            INSERT INTO consent_stats (username, decision, decision_time)
            VALUES (?, ?, ?)
        """, (username, decision, decision_time))
        
        conn.commit()

def get_stats():
    """Получение статистики из базы данных."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        
        # Общее количество сообщений
        cursor.execute("SELECT COUNT(*) FROM messages")
        total_messages = cursor.fetchone()[0]
        
        # Статистика по согласиям
        cursor.execute("SELECT decision, COUNT(*) FROM consent_stats GROUP BY decision")
        consent_counts = dict(cursor.fetchall())
        
        total_decisions = sum(consent_counts.values())
        yes_count = consent_counts.get('yes', 0)
        no_count = consent_counts.get('no', 0)
        
        consent_percentage = (yes_count / total_decisions * 100) if total_decisions > 0 else 0
        
        # Уникальные пользователи
        cursor.execute("SELECT COUNT(DISTINCT username) FROM consent_stats")
        unique_users = cursor.fetchone()[0]

    return {
        "total_messages": total_messages,
        "total_decisions": total_decisions,
        "yes_count": yes_count,
        "no_count": no_count,
        "consent_percentage": round(consent_percentage, 2),
        "unique_users": unique_users
    }

def get_user_messages_count(username):
    """Получение количества сообщений от конкретного пользователя."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM messages WHERE username = ?", (username,))
        return cursor.fetchone()[0]

def get_messages(sort_by='time_desc', username=None):
    """Получение сообщений из БД с сортировкой и фильтрацией."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = "SELECT username, incoming_request_time, request_text, response_text FROM messages"
        params = []
        
        if username:
            query += " WHERE username = ?"
            params.append(username)
            
        if sort_by == 'time_asc':
            query += " ORDER BY incoming_request_time ASC"
        elif sort_by == 'user_asc':
            query += " ORDER BY username ASC, incoming_request_time DESC"
        elif sort_by == 'user_desc':
            query += " ORDER BY username DESC, incoming_request_time DESC"
        else: # time_desc
            query += " ORDER BY incoming_request_time DESC"
            
        cursor.execute(query, params)
        return cursor.fetchall()

def get_unique_usernames():
    """Получение списка уникальных пользователей."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT username FROM messages ORDER BY username")
        return [row[0] for row in cursor.fetchall()]
