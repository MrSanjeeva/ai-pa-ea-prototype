"""
Test data ingestion module
"""
import sys
sys.path.insert(0, '.')

from src.ingest import load_emails, load_calendar, load_transcripts, get_all_data

print("Testing data ingestion...\n")

# Test loading all emails
print("1. Loading all emails...")
emails = load_emails()
print(f"   First email: {emails[0]['subject']}\n")

# Test loading emails with date range
print("2. Loading emails from Oct 15-17...")
filtered_emails = load_emails("2024-10-15", "2024-10-17")
print(f"   Found {len(filtered_emails)} emails in range\n")

# Test loading calendar
print("3. Loading calendar events...")
calendar = load_calendar("2024-10-15", "2024-10-22")
print(f"   First event: {calendar[0]['title']}\n")

# Test loading transcripts
print("4. Loading transcripts...")
transcripts = load_transcripts("2024-10-15", "2024-10-20")
print(f"   First transcript: {transcripts[0]['meeting_title']}\n")

# Test loading all data at once
print("5. Loading all data for Oct 15-22...")
all_data = get_all_data("2024-10-15", "2024-10-22")
print(f"   Emails: {len(all_data['emails'])}")
print(f"   Calendar: {len(all_data['calendar'])}")
print(f"   Transcripts: {len(all_data['transcripts'])}\n")

print("✅ All ingestion tests passed!")
