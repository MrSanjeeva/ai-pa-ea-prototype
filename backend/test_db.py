"""
Test database setup and basic operations
"""
import sys
sys.path.insert(0, '.')

from src.database import init_db

print("Testing database setup...\n")

# Initialize database
db = init_db("./data/test_tasks.db")

# Test inserting a source
print("1. Testing source insertion...")
db.insert_source(
    source_id="email_001",
    source_type="email",
    reference="Q4 Budget Discussion",
    occurred_at="2024-10-15 09:00:00",
    snippet="Can you send the Q4 budget to Finance by Friday?"
)
print("✓ Source inserted\n")

# Test inserting a person
print("2. Testing person insertion...")
person_id = db.insert_person("priya@company.com", "Priya Kumar", "Finance Lead")
print(f"✓ Person inserted with ID: {person_id}\n")

# Test inserting a task
print("3. Testing task insertion...")
task_id = db.insert_task(
    title="Send Q4 budget to Finance",
    owner_email="priya@company.com",
    due_date="2024-10-18",
    confidence=0.9,
    source_id="email_001",
    priority=85.0
)
print(f"✓ Task inserted with ID: {task_id}\n")

# Test retrieving tasks
print("4. Testing task retrieval...")
all_tasks = db.get_all_tasks()
print(f"✓ Retrieved {len(all_tasks)} tasks")
for task in all_tasks:
    print(f"   - {task['title']} (owner: {task['owner_email']}, priority: {task['priority']})\n")

# Test dependency insertion
print("5. Testing dependency insertion...")
task2_id = db.insert_task(
    title="Finalize vendor contract",
    owner_email="alex@company.com",
    due_date="2024-10-20",
    confidence=0.85,
    source_id="email_001",
    priority=70.0
)
db.insert_dependency(task2_id, task_id, "blocker")
print(f"✓ Dependency created: Task {task2_id} blocked by Task {task_id}\n")

# Test dependency count
dep_count = db.count_dependent_tasks(task_id)
print(f"6. Task {task_id} has {dep_count} dependent tasks\n")

# Test overdue tasks
print("7. Testing overdue task detection...")
overdue = db.get_overdue_tasks("2024-10-19")
print(f"✓ Found {len(overdue)} overdue tasks as of 2024-10-19")
for task in overdue:
    print(f"   - {task['title']} (due: {task['due_date']})\n")

print("✅ All database tests passed!")

db.close()
