"""
Task prioritization using weighted scoring (PDF Section 11).
"""
from datetime import datetime, timedelta
from typing import List, Dict
from src.config import PRIORITY_WEIGHTS, DATE_FORMAT
from src.database import Database


def calculate_urgency(due_date: str, current_date: str) -> float:
    """Calculate urgency score (0-1) based on due date."""
    if not due_date:
        return 0.3  # No date = moderate urgency
    
    try:
        due = datetime.strptime(due_date, DATE_FORMAT)
        current = datetime.strptime(current_date, DATE_FORMAT)
        days_until = (due - current).days
        
        if days_until < 0:
            return 1.0  # Overdue
        elif days_until == 0:
            return 0.95  # Due today
        elif days_until <= 2:
            return 0.85  # Due very soon
        elif days_until <= 7:
            return 0.65  # Due this week
        elif days_until <= 14:
            return 0.4  # Due within 2 weeks
        else:
            return 0.2  # Due later
            
    except (ValueError, TypeError):
        return 0.3


def calculate_impact(task: Dict) -> float:
    """Estimate task impact based on owner and context."""
    # Higher impact for C-level
    owner = (task.get('owner_email') or '').lower()
    if 'ceo' in owner or 'cfo' in owner:
        return 0.9
    elif 'vp' in owner or 'director' in owner:
        return 0.75
    
    # Higher impact for approval/decision tasks
    title = task.get('title', '').lower()
    if any(word in title for word in ['approve', 'sign-off', 'decision', 'review']):
        return 0.8
    elif any(word in title for word in ['finalize', 'complete', 'deliver']):
        return 0.7
    
    return 0.5  # Default impact


def calculate_recency(task: Dict, current_date: str) -> float:
    """Score based on how recently task was created."""
    created_at = task.get('created_at')
    if not created_at:
        return 0.5
    
    try:
        created = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
        current = datetime.strptime(current_date, DATE_FORMAT)
        days_old = (current - created).days
        
        if days_old == 0:
            return 1.0  # Created today
        elif days_old <= 2:
            return 0.8
        elif days_old <= 7:
            return 0.5
        else:
            return 0.2
            
    except (ValueError, TypeError):
        return 0.5


def calculate_priority(task: Dict, db: Database, current_date: str) -> float:
    """
    Calculate priority score 0-100 using formula from PDF Section 11.
    
    priority = 0.35*urgency + 0.25*impact + 0.20*dependency + 0.10*recency - 0.10*(1-confidence)
    """
    urgency = calculate_urgency(task.get('due_date'), current_date)
    impact = calculate_impact(task)
    recency = calculate_recency(task, current_date)
    confidence = task.get('confidence', 0.5)
    
    # Dependency: how many tasks depend on this one
    dep_count = db.count_dependent_tasks(task['id'])
    dependency = min(dep_count / 5.0, 1.0)  # Normalize to 0-1
    
    # Apply weights
    w = PRIORITY_WEIGHTS
    score = (
        w['urgency'] * urgency +
        w['impact'] * impact +
        w['dependency'] * dependency +
        w['recency'] * recency +
        w['confidence'] * confidence
    )
    
    # Scale to 0-100
    return round(score * 100, 1)


def prioritize_all_tasks(db: Database, current_date: str):
    """Calculate and update priorities for all open tasks."""
    tasks = db.get_all_tasks(status='open')
    
    for task in tasks:
        priority = calculate_priority(task, db, current_date)
        db.update_task_priority(task['id'], priority)
    
    print(f"✓ Updated priorities for {len(tasks)} tasks")


def get_top_priority_tasks(db: Database, limit: int = 10) -> List[Dict]:
    """Get top N priority tasks."""
    tasks = db.get_all_tasks(status='open')
    return sorted(tasks, key=lambda t: t['priority'], reverse=True)[:limit]
