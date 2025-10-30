"""
Configuration module for loading environment variables and app settings.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here":
    raise ValueError("OPENAI_API_KEY not set in .env file")

MODEL = "gpt-4o-mini"  # Cost-effective model for MVP
TEMPERATURE = 0.1      # Low temperature for consistent extraction

# Application Configuration
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# Database Configuration
DATABASE_PATH = os.getenv("DATABASE_PATH", "./backend/data/tasks.db")

# Date Configuration
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"

# Extraction Configuration
MAX_TEXT_LENGTH = 4000  # Limit to avoid token limits
BATCH_SIZE = 10

# Prioritization Weights (from PDF Section 11)
PRIORITY_WEIGHTS = {
    "urgency": 0.35,
    "impact": 0.25,
    "dependency": 0.20,
    "recency": 0.10,
    "confidence": -0.10
}

# Risk Detection Thresholds
RISK_THRESHOLDS = {
    "missing_owner_min": 2,      # Flag if > 2 tasks have no owner
    "urgent_window_days": 2,     # Flag tasks due within 2 days
    "cascade_dependency_min": 2  # Flag if >= 2 tasks depend on one
}

# Brief Configuration
PRIORITY_THRESHOLD = 70  # Only surface tasks scoring >= 70
MAX_BRIEF_TASKS = 5      # Show top 5 tasks in daily brief

print(f"✓ Config loaded: Environment={ENVIRONMENT}, Model={MODEL}")
