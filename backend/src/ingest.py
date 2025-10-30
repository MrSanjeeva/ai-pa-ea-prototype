"""
Data ingestion module - loads simulated emails, calendar, and transcripts.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from src.config import DATE_FORMAT


DATA_DIR = Path(__file__).parent.parent / "data"


def load_json_file(filename: str) -> List[Dict]:
    """Load JSON file from data directory."""
    filepath = DATA_DIR / filename
    if not filepath.exists():
        raise FileNotFoundError(f"Data file not found: {filepath}")
    
    with open(filepath, 'r') as f:
        return json.load(f)


def filter_by_date_range(items: List[Dict], date_field: str, 
                        start_date: str, end_date: str) -> List[Dict]:
    """Filter items by date range."""
    start = datetime.strptime(start_date, DATE_FORMAT)
    end = datetime.strptime(end_date, DATE_FORMAT)
    
    filtered = []
    for item in items:
        item_date_str = item.get(date_field, "")
        if not item_date_str:
            continue
        
        # Handle both date and datetime formats
        try:
            if "T" in item_date_str:
                item_date = datetime.fromisoformat(item_date_str.replace('Z', '+00:00'))
            else:
                item_date = datetime.strptime(item_date_str, DATE_FORMAT)
            
            if start <= item_date <= end:
                filtered.append(item)
        except ValueError:
            continue
    
    return filtered


def load_emails(start_date: str = None, end_date: str = None) -> List[Dict]:
    """
    Load email data, optionally filtered by date range.
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
    
    Returns:
        List of email dictionaries
    """
    emails = load_json_file("emails.json")
    
    if start_date and end_date:
        emails = filter_by_date_range(emails, "timestamp", start_date, end_date)
    
    print(f"Loaded {len(emails)} emails")
    return emails


def load_calendar(start_date: str = None, end_date: str = None) -> List[Dict]:
    """
    Load calendar events, optionally filtered by date range.
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
    
    Returns:
        List of calendar event dictionaries
    """
    events = load_json_file("calendar.json")
    
    if start_date and end_date:
        events = filter_by_date_range(events, "start_time", start_date, end_date)
    
    print(f"Loaded {len(events)} calendar events")
    return events


def load_transcripts(start_date: str = None, end_date: str = None) -> List[Dict]:
    """
    Load meeting transcripts, optionally filtered by date range.
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
    
    Returns:
        List of transcript dictionaries
    """
    transcripts = load_json_file("transcripts.json")
    
    if start_date and end_date:
        transcripts = filter_by_date_range(transcripts, "date", start_date, end_date)
    
    print(f"Loaded {len(transcripts)} meeting transcripts")
    return transcripts


def load_ground_truth() -> Dict:
    """Load ground truth labels for evaluation."""
    return load_json_file("ground_truth.json")


def get_all_data(start_date: str, end_date: str) -> Dict[str, List[Dict]]:
    """
    Load all data sources for a date range.
    
    Returns:
        Dictionary with 'emails', 'calendar', 'transcripts' keys
    """
    return {
        'emails': load_emails(start_date, end_date),
        'calendar': load_calendar(start_date, end_date),
        'transcripts': load_transcripts(start_date, end_date)
    }
