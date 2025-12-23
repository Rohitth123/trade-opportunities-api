import logging
from typing import List, Dict
from datetime import datetime

logger = logging.getLogger(__name__)

def format_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return datetime.utcnow().isoformat()

def clean_sector_name(sector: str) -> str:
    """Clean and validate sector name"""
    return sector.strip().lower()

def validate_sector(sector: str) -> tuple[bool, str]:
    """Validate sector input"""
    if not sector or not sector.strip():
        return False, "Sector name cannot be empty"
    
    if len(sector) < 2:
        return False, "Sector name too short"
    
    if len(sector) > 100:
        return False, "Sector name too long"
    
    return True, ""

def log_request(user: str, sector: str, status: str = "initiated"):
    """Log API request"""
    logger.info(f"Analysis {status} - Sector: {sector}, User: {user}")

def log_error(operation: str, error: str):
    """Log error with context"""
    logger.error(f"Error during {operation}: {error}")
