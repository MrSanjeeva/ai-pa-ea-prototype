"""
Daily brief generation module.
"""
from typing import List, Dict
from src.config import PRIORITY_THRESHOLD, MAX_BRIEF_TASKS
from src.database import Database
from src.prioritize import get_top_priority_tasks
from src.risk_detector import detect_risks


def generate_daily_brief(db: Database, current_date: str) -> str:
    """
    Generate daily brief with top priorities and risks.
    
    Format based on PDF Section 10.
    """
    # Get top priority tasks
    top_tasks = get_top_priority_tasks(db, limit=MAX_BRIEF_TASKS)
    high_priority = [t for t in top_tasks if t['priority'] >= PRIORITY_THRESHOLD]
    
    # Detect risks
    risks = detect_risks(db, current_date)
    
    # Build brief
    brief = f"""
═══════════════════════════════════════════
        DAILY BRIEF - {current_date}
═══════════════════════════════════════════

"""
    
    # Risks section
    if risks:
        brief += "🚨 RISKS & BLOCKERS:\n"
        for risk in risks:
            if risk['severity'] == 'high':
                brief += f"   ⚠️  {risk['message']}\n"
                for task in risk.get('tasks', [])[:2]:
                    brief += f"       → {task['title']}"
                    if 'owner' in task:
                        brief += f" (owner: {task['owner']})"
                    if 'due_date' in task:
                        brief += f" [due: {task['due_date']}]"
                    brief += "\n"
                brief += "\n"
    else:
        brief += "✓ No critical risks detected\n\n"
    
    # Top priorities
    brief += f"📌 TOP {len(high_priority)} PRIORITIES:\n"
    for i, task in enumerate(high_priority, 1):
        brief += f"\n{i}. {task['title']}\n"
        brief += f"   Owner: {task['owner_email'] or 'Unassigned'}\n"
        brief += f"   Due: {task['due_date'] or 'No deadline'}\n"
        brief += f"   Priority Score: {task['priority']}/100\n"
        
        # Show dependencies if any
        deps = db.get_dependencies(task['id'])
        if deps:
            brief += f"   ⚠️ Blocked by: {deps[0]['depends_on_title']}\n"
    
    if not high_priority:
        brief += "   No high-priority tasks for today\n"
    
    # Summary stats
    all_open = db.get_all_tasks(status='open')
    brief += f"\n\n📊 SUMMARY:\n"
    brief += f"   Total open tasks: {len(all_open)}\n"
    brief += f"   High priority: {len(high_priority)}\n"
    brief += f"   Active risks: {len([r for r in risks if r['severity'] == 'high'])}\n"
    
    brief += "\n═══════════════════════════════════════════\n"
    
    return brief


def save_brief(filepath: str, content: str):
    """Save brief to file."""
    with open(filepath, 'w') as f:
        f.write(content)
