"""
FastAPI REST server for AI PA/EA prototype.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import init_db
from src.prioritize import get_top_priority_tasks
from src.risk_detector import detect_risks
from src.brief import generate_daily_brief

app = FastAPI(
    title="AI PA/EA API",
    description="REST API for AI Personal/Executive Assistant",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],  # Vite ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database connection
db = init_db()


@app.get("/")
def read_root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "message": "AI PA/EA API is running",
        "version": "1.0.0"
    }


@app.get("/tasks")
def get_tasks(status: str = None, limit: int = 50) -> List[Dict]:
    """
    Get all tasks, optionally filtered by status.
    
    Args:
        status: Filter by status ('open', 'completed', 'blocked')
        limit: Maximum number of tasks to return
    """
    tasks = db.get_all_tasks(status=status)
    return tasks[:limit]


@app.get("/tasks/top")
def get_top_tasks(limit: int = 10) -> List[Dict]:
    """Get top priority tasks."""
    return get_top_priority_tasks(db, limit=limit)


@app.get("/tasks/{task_id}")
def get_task(task_id: int) -> Dict:
    """Get a specific task by ID."""
    cursor = db.conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task_dict = dict(task)
    
    # Add dependencies
    task_dict['dependencies'] = db.get_dependencies(task_id)
    
    # Add source information
    cursor.execute("SELECT * FROM sources WHERE id = ?", (task_dict['source_id'],))
    source = cursor.fetchone()
    if source:
        task_dict['source'] = dict(source)
    
    return task_dict


@app.get("/risks")
def get_risks(date: str = None) -> List[Dict]:
    """
    Get current risks and blockers.
    
    Args:
        date: Date in YYYY-MM-DD format (defaults to today)
    """
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    
    return detect_risks(db, date)


@app.get("/brief")
def get_brief(date: str = None) -> Dict:
    """
    Get daily brief for a specific date.
    
    Args:
        date: Date in YYYY-MM-DD format (defaults to today)
    """
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    
    brief_text = generate_daily_brief(db, date)
    
    # Also return structured data
    top_tasks = get_top_priority_tasks(db, limit=5)
    risks = detect_risks(db, date)
    
    return {
        "date": date,
        "brief_text": brief_text,
        "top_tasks": top_tasks,
        "risks": risks
    }


@app.get("/stats")
def get_stats() -> Dict:
    """Get overall statistics."""
    all_tasks = db.get_all_tasks()
    open_tasks = db.get_all_tasks(status='open')
    
    cursor = db.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM dependencies")
    dep_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(DISTINCT owner_email) FROM tasks WHERE owner_email IS NOT NULL")
    people_count = cursor.fetchone()[0]
    
    return {
        "total_tasks": len(all_tasks),
        "open_tasks": len(open_tasks),
        "completed_tasks": len([t for t in all_tasks if t['status'] == 'completed']),
        "dependencies": dep_count,
        "people": people_count,
        "avg_priority": sum(t['priority'] for t in open_tasks) / len(open_tasks) if open_tasks else 0
    }


@app.get("/people")
def get_people() -> List[Dict]:
    """Get all people with task counts."""
    cursor = db.conn.cursor()
    cursor.execute("""
        SELECT p.*, COUNT(t.id) as task_count
        FROM people p
        LEFT JOIN tasks t ON p.id = t.owner_id
        GROUP BY p.id
        ORDER BY task_count DESC
    """)
    
    return [dict(row) for row in cursor.fetchall()]


if __name__ == "__main__":
    import uvicorn
    print("\n🚀 Starting AI PA/EA API server...")
    print("📍 API docs: http://localhost:8000/docs")
    print("📍 Frontend: http://localhost:5173\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
