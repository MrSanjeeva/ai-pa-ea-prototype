"""
Database module for task/dependency graph storage using SQLite.
Schema based on PDF Section 7.
"""
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

from src.config import DATABASE_PATH, DATE_FORMAT, DATETIME_FORMAT


class Database:
    def __init__(self, db_path: str = None):
        """Initialize database connection and create tables if needed."""
        if db_path is None:
            db_path = DATABASE_PATH
        
        # Ensure directory exists
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        self.create_tables()
    
    def create_tables(self):
        """Create database schema based on PDF Section 7."""
        cursor = self.conn.cursor()
        
        # People table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS people (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                name TEXT,
                role TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Sources table (where tasks originated)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sources (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,  -- 'email', 'calendar', 'transcript'
                reference TEXT,       -- email subject, meeting title, etc.
                occurred_at TIMESTAMP NOT NULL,
                snippet TEXT,         -- First 200 chars for context
                raw_data TEXT,        -- Full JSON of original data
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Tasks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                owner_id INTEGER,
                owner_email TEXT,
                due_date DATE,
                status TEXT DEFAULT 'open',  -- 'open', 'completed', 'blocked'
                priority REAL DEFAULT 0.0,    -- 0-100 score
                confidence REAL DEFAULT 0.0,  -- 0.0-1.0 extraction confidence
                source_id TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (owner_id) REFERENCES people(id),
                FOREIGN KEY (source_id) REFERENCES sources(id)
            )
        """)
        
        # Dependencies table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS dependencies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                depends_on_task_id INTEGER NOT NULL,
                type TEXT DEFAULT 'blocker',  -- 'blocker', 'follow-up'
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks(id),
                FOREIGN KEY (depends_on_task_id) REFERENCES tasks(id)
            )
        """)
        
        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority DESC)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_dependencies_task ON dependencies(task_id)")
        
        self.conn.commit()
        print(f"✓ Database initialized: {self.db_path}")
    
    def insert_person(self, email: str, name: str = None, role: str = None) -> int:
        """Insert or get person by email."""
        cursor = self.conn.cursor()
        
        # Check if person exists
        cursor.execute("SELECT id FROM people WHERE email = ?", (email,))
        result = cursor.fetchone()
        
        if result:
            return result[0]
        
        # Insert new person
        cursor.execute(
            "INSERT INTO people (email, name, role) VALUES (?, ?, ?)",
            (email, name, role)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def insert_source(self, source_id: str, source_type: str, reference: str,
                     occurred_at: str, snippet: str, raw_data: str = None):
        """Insert source record."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO sources (id, type, reference, occurred_at, snippet, raw_data)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (source_id, source_type, reference, occurred_at, snippet, raw_data))
        self.conn.commit()
    
    def insert_task(self, title: str, owner_email: str, due_date: str,
                   confidence: float, source_id: str, priority: float = 0.0) -> int:
        """Insert task and return task ID."""
        cursor = self.conn.cursor()
        
        # Get or create person
        owner_id = None
        if owner_email:
            owner_id = self.insert_person(owner_email)
        
        cursor.execute("""
            INSERT INTO tasks (title, owner_id, owner_email, due_date, confidence, source_id, priority)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (title, owner_id, owner_email, due_date, confidence, source_id, priority))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def insert_dependency(self, task_id: int, depends_on_task_id: int, dep_type: str = "blocker"):
        """Insert dependency relationship."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO dependencies (task_id, depends_on_task_id, type)
            VALUES (?, ?, ?)
        """, (task_id, depends_on_task_id, dep_type))
        self.conn.commit()
    
    def get_all_tasks(self, status: str = None) -> List[Dict]:
        """Get all tasks, optionally filtered by status."""
        cursor = self.conn.cursor()
        
        if status:
            cursor.execute("SELECT * FROM tasks WHERE status = ? ORDER BY priority DESC", (status,))
        else:
            cursor.execute("SELECT * FROM tasks ORDER BY priority DESC")
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_tasks_by_date_range(self, start_date: str, end_date: str) -> List[Dict]:
        """Get tasks with due dates in range."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM tasks 
            WHERE due_date BETWEEN ? AND ?
            ORDER BY due_date, priority DESC
        """, (start_date, end_date))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_overdue_tasks(self, current_date: str) -> List[Dict]:
        """Get tasks past due date."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM tasks 
            WHERE due_date < ? AND status != 'completed'
            ORDER BY due_date
        """, (current_date,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_dependencies(self, task_id: int) -> List[Dict]:
        """Get all dependencies for a task."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT d.*, t.title as depends_on_title 
            FROM dependencies d
            JOIN tasks t ON d.depends_on_task_id = t.id
            WHERE d.task_id = ?
        """, (task_id,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def count_dependent_tasks(self, task_id: int) -> int:
        """Count how many tasks depend on this one."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) FROM dependencies WHERE depends_on_task_id = ?
        """, (task_id,))
        
        return cursor.fetchone()[0]
    
    def update_task_priority(self, task_id: int, priority: float):
        """Update task priority score."""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE tasks SET priority = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (priority, task_id))
        self.conn.commit()
    
    def close(self):
        """Close database connection."""
        self.conn.close()


def init_db(db_path: str = None) -> Database:
    """Initialize and return database instance."""
    return Database(db_path)
