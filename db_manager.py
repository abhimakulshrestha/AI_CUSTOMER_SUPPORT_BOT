# Goal: Implement AI-driven FAQ chatbot backend for simulated customer support.
# Cursor should maintain modular structure and Flask REST endpoints.

"""
Database management module for the AI Customer Support Bot.
Handles SQLite database operations for sessions, messages, and escalations.
"""

import sqlite3
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from utils import MAX_SESSION_HISTORY

class DatabaseManager:
    """Manages SQLite database operations for the support bot."""
    
    def __init__(self, db_path: str = "support_bot.db"):
        """Initialize database manager with specified database path."""
        self.db_path = db_path
        self.init_db()
    
    def init_db(self) -> None:
        """Create required tables if they don't exist."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Messages table for chat history
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    message TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Escalations table for tracking escalated queries
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS escalations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    query TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Sessions table for session metadata
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT UNIQUE NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    last_activity DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
    
    def save_message(self, session_id: str, role: str, message: str) -> None:
        """Insert a message into the messages table."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO messages (session_id, role, message)
                VALUES (?, ?, ?)
            """, (session_id, role, message))
            
            # Update session last activity
            cursor.execute("""
                INSERT OR REPLACE INTO sessions (session_id, last_activity)
                VALUES (?, CURRENT_TIMESTAMP)
            """, (session_id,))
            
            conn.commit()
    
    def get_conversation(self, session_id: str, limit: int = MAX_SESSION_HISTORY) -> List[Dict[str, Any]]:
        """Retrieve conversation history for a session."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT role, message, timestamp
                FROM messages
                WHERE session_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (session_id, limit))
            
            messages = []
            for row in cursor.fetchall():
                messages.append({
                    "role": row["role"],
                    "message": row["message"],
                    "timestamp": row["timestamp"]
                })
            
            # Return messages in chronological order
            return list(reversed(messages))
    
    def log_escalation(self, session_id: str, query: str, reason: str) -> None:
        """Log an escalation to the escalations table."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO escalations (session_id, query, reason)
                VALUES (?, ?, ?)
            """, (session_id, query, reason))
            conn.commit()
    
    def get_escalations(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Retrieve recent escalations."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT session_id, query, reason, created_at
                FROM escalations
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))
            
            escalations = []
            for row in cursor.fetchall():
                escalations.append({
                    "session_id": row["session_id"],
                    "query": row["query"],
                    "reason": row["reason"],
                    "created_at": row["created_at"]
                })
            
            return escalations
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get basic statistics about sessions and messages."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Count total messages
            cursor.execute("SELECT COUNT(*) FROM messages")
            total_messages = cursor.fetchone()[0]
            
            # Count total sessions
            cursor.execute("SELECT COUNT(*) FROM sessions")
            total_sessions = cursor.fetchone()[0]
            
            # Count total escalations
            cursor.execute("SELECT COUNT(*) FROM escalations")
            total_escalations = cursor.fetchone()[0]
            
            return {
                "total_messages": total_messages,
                "total_sessions": total_sessions,
                "total_escalations": total_escalations
            }
    
    def cleanup_old_sessions(self, days_old: int = 30) -> int:
        """Remove sessions and messages older than specified days."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Delete old messages
            cursor.execute("""
                DELETE FROM messages
                WHERE timestamp < datetime('now', '-{} days')
            """.format(days_old))
            deleted_messages = cursor.rowcount
            
            # Delete old sessions
            cursor.execute("""
                DELETE FROM sessions
                WHERE last_activity < datetime('now', '-{} days')
            """.format(days_old))
            deleted_sessions = cursor.rowcount
            
            # Delete old escalations
            cursor.execute("""
                DELETE FROM escalations
                WHERE created_at < datetime('now', '-{} days')
            """.format(days_old))
            deleted_escalations = cursor.rowcount
            
            conn.commit()
            
            return deleted_messages + deleted_sessions + deleted_escalations
