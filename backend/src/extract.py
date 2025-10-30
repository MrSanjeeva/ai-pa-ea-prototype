"""
Task extraction module using OpenAI API.
Extracts tasks, owners, due dates, and dependencies from text.
"""
from openai import OpenAI
from src.config import OPENAI_API_KEY, MODEL, TEMPERATURE, MAX_TEXT_LENGTH
import json
from datetime import datetime, timedelta
from typing import List, Dict, Tuple

client = OpenAI(api_key=OPENAI_API_KEY)

# System prompt for task extraction
SYSTEM_PROMPT = """You are a precise task extraction assistant for an executive assistant AI. 
Your job is to extract ONLY actionable tasks from communications.
Always return valid JSON. Be conservative - only extract clear, actionable commitments."""

# Main extraction prompt template
EXTRACTION_PROMPT = """Extract all actionable tasks from the following {source_type}.

Return ONLY valid JSON with this exact structure:
{{
  "tasks": [
    {{
      "title": "Brief, clear description of the task",
      "owner": "email@example.com or name",
      "due_date": "YYYY-MM-DD or null",
      "confidence": 0.0-1.0,
      "reasoning": "Why this is a task"
    }}
  ],
  "dependencies": [
    {{
      "task_title": "Task A title",
      "depends_on": "Task B title",
      "type": "blocker"
    }}
  ]
}}

RULES:
1. Only extract ACTIONABLE tasks (deliverables, reviews, approvals, decisions)
2. Ignore: pleasantries, acknowledgments, status updates without action
3. Extract owner from:
   - Direct assignment: "John, please..."
   - Sender if they commit: "I'll..."
   - Infer from context if clear
4. Due dates:
   - Parse explicit dates: "by Friday", "October 18", "EOD"
   - Current date for reference: {current_date}
   - Use null if no date mentioned
5. Dependencies:
   - Detect "waiting on", "blocked by", "need X before Y"
   - Only include if explicitly stated
6. Confidence:
   - 0.9-1.0: Clear, explicit task
   - 0.7-0.8: Implicit but clear from context
   - 0.5-0.6: Vague or ambiguous
   - Below 0.5: Don't extract

{source_type} content:
---
{text}
---

Metadata:
- From: {from_field}
- Date: {date}
"""


def parse_relative_date(date_str: str, reference_date: str) -> str:
    """
    Parse relative date strings to YYYY-MM-DD format.
    
    Args:
        date_str: String like "Friday", "next week", "EOD", etc.
        reference_date: Reference date in YYYY-MM-DD format
    
    Returns:
        Parsed date in YYYY-MM-DD format or None
    """
    if not date_str or date_str == "null":
        return None
    
    # If already in correct format
    if len(date_str) == 10 and date_str.count('-') == 2:
        return date_str
    
    ref = datetime.strptime(reference_date, "%Y-%m-%d")
    
    # Simple heuristics
    date_lower = date_str.lower()
    
    if "today" in date_lower or "eod" in date_lower:
        return ref.strftime("%Y-%m-%d")
    elif "tomorrow" in date_lower:
        return (ref + timedelta(days=1)).strftime("%Y-%m-%d")
    elif "friday" in date_lower:
        # Find next Friday
        days_ahead = 4 - ref.weekday()
        if days_ahead <= 0:
            days_ahead += 7
        return (ref + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
    elif "next week" in date_lower:
        return (ref + timedelta(days=7)).strftime("%Y-%m-%d")
    elif "month" in date_lower and "end" in date_lower:
        # End of current month
        next_month = ref.replace(day=28) + timedelta(days=4)
        return (next_month - timedelta(days=next_month.day)).strftime("%Y-%m-%d")
    
    # Return as-is if we can't parse
    return date_str


def extract_tasks_from_text(source_type: str, text: str, metadata: Dict,
                            current_date: str) -> Tuple[List[Dict], List[Dict]]:
    """
    Extract tasks and dependencies using OpenAI.
    
    Args:
        source_type: 'email', 'calendar', or 'transcript'
        text: The content to extract from
        metadata: Dict with 'id', 'from', 'date', etc.
        current_date: Reference date in YYYY-MM-DD format
    
    Returns:
        Tuple of (tasks list, dependencies list)
    """
    # Truncate text if too long
    truncated_text = text[:MAX_TEXT_LENGTH]
    
    prompt = EXTRACTION_PROMPT.format(
        source_type=source_type,
        text=truncated_text,
        from_field=metadata.get('from', 'unknown'),
        date=metadata.get('date', current_date),
        current_date=current_date
    )
    
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=TEMPERATURE,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        tasks = result.get('tasks', [])
        dependencies = result.get('dependencies', [])
        
        # Post-process tasks
        for task in tasks:
            # Parse relative dates
            if task.get('due_date'):
                task['due_date'] = parse_relative_date(task['due_date'], current_date)
            
            # Add source metadata
            task['source_id'] = metadata.get('id')
            task['source_type'] = source_type
            task['source_snippet'] = text[:200]
        
        return tasks, dependencies
        
    except Exception as e:
        print(f"Extraction error for {metadata.get('id')}: {e}")
        return [], []


def extract_from_email(email: Dict, current_date: str) -> Tuple[List[Dict], List[Dict]]:
    """Extract tasks from email."""
    text = f"""Subject: {email['subject']}
From: {email['from']}
To: {', '.join(email['to']) if isinstance(email['to'], list) else email['to']}

{email['body']}"""
    
    metadata = {
        'id': email['id'],
        'from': email['from'],
        'date': email['timestamp'][:10] if 'T' in email['timestamp'] else email['timestamp']
    }
    
    return extract_tasks_from_text('email', text, metadata, current_date)


def extract_from_calendar(event: Dict, current_date: str) -> Tuple[List[Dict], List[Dict]]:
    """Extract tasks from calendar event."""
    attendees_str = ', '.join(event['attendees']) if isinstance(event['attendees'], list) else str(event['attendees'])
    
    text = f"""Meeting: {event['title']}
Time: {event['start_time']}
Attendees: {attendees_str}

Description: {event.get('description', 'No description')}"""
    
    metadata = {
        'id': event['id'],
        'from': 'calendar_event',
        'date': event['start_time'][:10] if 'T' in event['start_time'] else event['start_time']
    }
    
    return extract_tasks_from_text('calendar event', text, metadata, current_date)


def extract_from_transcript(transcript: Dict, current_date: str) -> Tuple[List[Dict], List[Dict]]:
    """Extract tasks from meeting transcript."""
    # Combine messages into readable format
    messages = transcript.get('messages', [])
    text = f"Meeting: {transcript['meeting_title']}\n\nConversation:\n"
    text += "\n".join([
        f"{msg['speaker']} ({msg['timestamp']}): {msg['text']}"
        for msg in messages
    ])
    
    metadata = {
        'id': transcript['id'],
        'from': 'meeting_transcript',
        'date': transcript['date'][:10] if 'T' in transcript['date'] else transcript['date']
    }
    
    return extract_tasks_from_text('meeting transcript', text, metadata, current_date)


def batch_extract(sources: List[Dict], source_type: str, current_date: str) -> Tuple[List[Dict], List[Dict]]:
    """
    Extract tasks from multiple sources.
    
    Returns:
        Tuple of (all_tasks, all_dependencies)
    """
    all_tasks = []
    all_dependencies = []
    
    extract_func = {
        'email': extract_from_email,
        'calendar': extract_from_calendar,
        'transcript': extract_from_transcript
    }.get(source_type)
    
    if not extract_func:
        raise ValueError(f"Unknown source type: {source_type}")
    
    for i, source in enumerate(sources):
        print(f"  Extracting from {source_type} {i+1}/{len(sources)}: {source.get('id', 'unknown')}")
        
        tasks, deps = extract_func(source, current_date)
        all_tasks.extend(tasks)
        all_dependencies.extend(deps)
    
    return all_tasks, all_dependencies
