"""
Utility functions for time calculations
"""
from datetime import datetime, timedelta
import pytz


def get_next_funding_time():
    """
    Calculate next funding time (every 8 hours at 00:00, 08:00, 16:00 UTC)
    Returns: datetime object of next funding time
    """
    now = datetime.now(pytz.UTC)
    current_hour = now.hour
    
    # Funding times: 0, 8, 16
    funding_hours = [0, 8, 16]
    
    # Find next funding hour
    next_funding_hour = None
    for hour in funding_hours:
        if hour > current_hour:
            next_funding_hour = hour
            break
    
    # If no funding hour found today, use first hour of next day
    if next_funding_hour is None:
        next_funding_time = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    else:
        next_funding_time = now.replace(hour=next_funding_hour, minute=0, second=0, microsecond=0)
    
    return next_funding_time


def get_minutes_until_funding():
    """
    Calculate minutes until next funding
    Returns: int (minutes)
    """
    now = datetime.now(pytz.UTC)
    next_funding = get_next_funding_time()
    diff = next_funding - now
    return int(diff.total_seconds() / 60)


def should_send_notification(minutes_before=5):
    """
    Check if we should send notification (5 minutes before funding)
    Returns: bool
    """
    minutes_until = get_minutes_until_funding()
    # Send notification when we're within the time window (e.g., 5 minutes)
    return minutes_until <= minutes_before and minutes_until > 0


def format_time_until_funding():
    """
    Format time until next funding as human-readable string
    Returns: str
    """
    minutes = get_minutes_until_funding()
    hours = minutes // 60
    mins = minutes % 60
    
    if hours > 0:
        return f"{hours}ч {mins}м"
    else:
        return f"{mins}м"
