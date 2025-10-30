"""
Test OpenAI extraction module
"""
import sys
sys.path.insert(0, '.')

from src.extract import extract_from_email, extract_from_transcript
from src.ingest import load_emails, load_transcripts
import json

print("Testing OpenAI extraction...\n")

# Load first email
emails = load_emails()
test_email = emails[0]

print(f"1. Testing extraction from email: '{test_email['subject']}'")
print(f"   From: {test_email['from']}")
print(f"   Body snippet: {test_email['body'][:100]}...\n")

# Extract tasks
tasks, dependencies = extract_from_email(test_email, "2024-10-15")

print(f"   ✓ Extracted {len(tasks)} tasks:")
for task in tasks:
    print(f"      - {task['title']}")
    print(f"        Owner: {task['owner']}, Due: {task['due_date']}, Confidence: {task['confidence']}")

if dependencies:
    print(f"\n   ✓ Found {len(dependencies)} dependencies:")
    for dep in dependencies:
        print(f"      - '{dep['task_title']}' depends on '{dep['depends_on']}'")
else:
    print("\n   No dependencies detected")

# Test with transcript
print("\n\n2. Testing extraction from transcript...")
transcripts = load_transcripts()
test_transcript = transcripts[0]

print(f"   Meeting: '{test_transcript['meeting_title']}'")
print(f"   Messages: {len(test_transcript['messages'])}\n")

tasks, dependencies = extract_from_transcript(test_transcript, "2024-10-15")

print(f"   ✓ Extracted {len(tasks)} tasks:")
for task in tasks:
    print(f"      - {task['title']}")
    print(f"        Owner: {task['owner']}, Due: {task['due_date']}, Confidence: {task['confidence']}")

if dependencies:
    print(f"\n   ✓ Found {len(dependencies)} dependencies:")
    for dep in dependencies:
        print(f"      - '{dep['task_title']}' depends on '{dep['depends_on']}'")

print("\n✅ Extraction tests complete!")
print("\nNote: Check if extracted tasks match expectations:")
print("- Email should extract: Q4 budget task for Priya, pricing deck for Alex")
print("- Transcript should extract: Finance approval, Q4 forecast, pricing deck update")
