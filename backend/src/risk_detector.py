"""
Risk and gap detection module.
"""
from datetime import datetime, timedelta
from typing import List, Dict
from src.config import RISK_THRESHOLDS, DATE_FORMAT
from src.database import Database


def detect_risks(db: Database, current_date: str) -> List[Dict]:
    """Detect actionable risks without noise."""
    risks = []
    
    # 1. Overdue tasks
    overdue = db.get_overdue_tasks(current_date)
    if overdue:
        risks.append({
            'type': 'overdue',
            'severity': 'high',
            'count': len(overdue),
            'message': f"{len(overdue)} task(s) overdue",
            'tasks': [{'id': t['id'], 'title': t['title'], 'owner': t['owner_email'], 
                      'due_date': t['due_date']} for t in overdue[:3]]
        })
    
    # 2. Missing owners
    cursor = db.conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE (owner_email IS NULL OR owner_email = '') AND status = 'open'")
    no_owner = cursor.fetchall()
    
    if len(no_owner) > RISK_THRESHOLDS['missing_owner_min']:
        risks.append({
            'type': 'missing_owner',
            'severity': 'medium',
            'count': len(no_owner),
            'message': f"{len(no_owner)} task(s) with unclear ownership",
            'tasks': [{'id': dict(t)['id'], 'title': dict(t)['title']} for t in no_owner[:3]]
        })
    
    # 3. Blocked chains (tasks waiting on overdue blockers)
    cursor.execute("""
        SELECT t1.* FROM tasks t1
        JOIN dependencies d ON t1.id = d.task_id
        JOIN tasks t2 ON d.depends_on_task_id = t2.id
        WHERE t2.due_date < ? AND t2.status != 'completed'
    """, (current_date,))
    blocked = cursor.fetchall()
    
    if blocked:
        risks.append({
            'type': 'blocked_chain',
            'severity': 'high',
            'count': len(blocked),
            'message': f"{len(blocked)} task(s) blocked by overdue items",
            'tasks': [{'id': dict(t)['id'], 'title': dict(t)['title'], 
                      'owner': dict(t)['owner_email']} for t in blocked[:3]]
        })
    
    # 4. Urgent tasks with dependencies (cascade risk)
    urgent_date = (datetime.strptime(current_date, DATE_FORMAT) + 
                  timedelta(days=RISK_THRESHOLDS['urgent_window_days'])).strftime(DATE_FORMAT)
    
    cursor.execute("""
        SELECT t1.*, COUNT(d.task_id) as dependent_count 
        FROM tasks t1
        JOIN dependencies d ON t1.id = d.depends_on_task_id
        WHERE t1.due_date BETWEEN ? AND ?
        AND t1.status != 'completed'
        GROUP BY t1.id
        HAVING COUNT(d.task_id) >= ?
    """, (current_date, urgent_date, RISK_THRESHOLDS['cascade_dependency_min']))
    cascade = cursor.fetchall()
    
    if cascade:
        risks.append({
            'type': 'cascade_risk',
            'severity': 'medium',
            'count': len(cascade),
            'message': f"{len(cascade)} critical task(s) due soon with dependents",
            'tasks': [{'id': dict(t)['id'], 'title': dict(t)['title'], 
                      'due_date': dict(t)['due_date']} for t in cascade[:3]]
        })
    
    return risks
