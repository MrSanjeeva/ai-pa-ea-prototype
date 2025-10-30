"""
Main pipeline orchestrator - runs end-to-end extraction and briefing.
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta

from src.database import init_db
from src.ingest import get_all_data
from src.extract import batch_extract
from src.prioritize import prioritize_all_tasks
from src.brief import generate_daily_brief, save_brief


def run_pipeline(start_date: str = "2024-10-15", end_date: str = "2024-10-22"):
    """
    Run full AI PA/EA pipeline.
    
    Steps:
    1. Load simulated data
    2. Extract tasks using OpenAI
    3. Store in database
    4. Calculate priorities
    5. Generate daily briefs
    """
    print("\n" + "="*60)
    print(" AI PA/EA PROTOTYPE - PIPELINE")
    print("="*60 + "\n")
    
    # Initialize database
    print("📦 Initializing database...")
    db = init_db()
    
    # Load data
    print(f"\n📥 Loading data from {start_date} to {end_date}...")
    data = get_all_data(start_date, end_date)
    
    total_sources = len(data['emails']) + len(data['calendar']) + len(data['transcripts'])
    print(f"   Total sources: {total_sources}\n")
    
    # Extract tasks from all sources
    print("🔍 Extracting tasks using OpenAI...\n")
    
    all_tasks = []
    all_dependencies = []
    
    # Extract from emails
    if data['emails']:
        print(f"📧 Processing {len(data['emails'])} emails...")
        email_tasks, email_deps = batch_extract(data['emails'], 'email', start_date)
        all_tasks.extend(email_tasks)
        all_dependencies.extend(email_deps)
        print(f"   ✓ Extracted {len(email_tasks)} tasks, {len(email_deps)} dependencies\n")
    
    # Extract from calendar
    if data['calendar']:
        print(f"📅 Processing {len(data['calendar'])} calendar events...")
        cal_tasks, cal_deps = batch_extract(data['calendar'], 'calendar', start_date)
        all_tasks.extend(cal_tasks)
        all_dependencies.extend(cal_deps)
        print(f"   ✓ Extracted {len(cal_tasks)} tasks, {len(cal_deps)} dependencies\n")
    
    # Extract from transcripts
    if data['transcripts']:
        print(f"🎙️ Processing {len(data['transcripts'])} transcripts...")
        trans_tasks, trans_deps = batch_extract(data['transcripts'], 'transcript', start_date)
        all_tasks.extend(trans_tasks)
        all_dependencies.extend(trans_deps)
        print(f"   ✓ Extracted {len(trans_tasks)} tasks, {len(trans_deps)} dependencies\n")
    
    print(f"✅ Total extraction: {len(all_tasks)} tasks, {len(all_dependencies)} dependencies\n")
    
    # Store tasks in database
    print("💾 Storing tasks in database...")
    task_id_map = {}  # Map task titles to IDs for dependency linking
    
    for task in all_tasks:
        # Insert source first
        db.insert_source(
            source_id=task['source_id'],
            source_type=task['source_type'],
            reference=task['source_snippet'][:100],
            occurred_at=start_date,
            snippet=task['source_snippet']
        )
        
        # Insert task
        task_id = db.insert_task(
            title=task['title'],
            owner_email=task.get('owner', ''),
            due_date=task.get('due_date'),
            confidence=task.get('confidence', 0.8),
            source_id=task['source_id']
        )
        task_id_map[task['title']] = task_id
    
    print(f"   ✓ Stored {len(all_tasks)} tasks\n")
    
    # Store dependencies
    print("🔗 Creating dependency links...")
    dep_count = 0
    for dep in all_dependencies:
        task_title = dep.get('task_title')
        depends_on_title = dep.get('depends_on')
        
        if task_title in task_id_map and depends_on_title in task_id_map:
            db.insert_dependency(
                task_id=task_id_map[task_title],
                depends_on_task_id=task_id_map[depends_on_title],
                dep_type=dep.get('type', 'blocker')
            )
            dep_count += 1
    
    print(f"   ✓ Created {dep_count} dependency links\n")
    
    # Calculate priorities
    print("⚡ Calculating task priorities...")
    prioritize_all_tasks(db, start_date)
    print()
    
    # Generate daily briefs
    print("📝 Generating daily briefs...")
    output_dir = Path("outputs/daily_briefs")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    current = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    brief_count = 0
    
    while current <= end:
        date_str = current.strftime("%Y-%m-%d")
        brief = generate_daily_brief(db, date_str)
        
        filepath = output_dir / f"{date_str}.txt"
        save_brief(str(filepath), brief)
        
        print(f"   ✓ {date_str}")
        brief_count += 1
        current += timedelta(days=1)
    
    print(f"\n✅ Generated {brief_count} daily briefs in {output_dir}\n")
    
    # Final summary
    print("="*60)
    print(" PIPELINE COMPLETE")
    print("="*60)
    print(f"\n📊 Summary:")
    print(f"   Tasks extracted: {len(all_tasks)}")
    print(f"   Dependencies detected: {dep_count}")
    print(f"   Daily briefs generated: {brief_count}")
    print(f"   Output directory: {output_dir.absolute()}")
    print(f"\n💡 Next: View daily brief at {output_dir}/{start_date}.txt\n")
    
    db.close()


if __name__ == "__main__":
    # Run with default date range
    run_pipeline()
