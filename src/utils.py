"""Utility functions for date handling and formatting."""
from datetime import datetime, timedelta, timezone
from dateutil import parser


def get_current_week_range():
    """
    Get the start and end datetime for the current week (Monday to Sunday).

    Returns:
        tuple: (start_datetime, end_datetime) for the current week (timezone-aware)
    """
    today = datetime.now(timezone.utc)
    # Monday is 0, Sunday is 6
    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)

    # Set to beginning and end of day
    start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_week = end_of_week.replace(hour=23, minute=59, second=59, microsecond=999999)

    return start_of_week, end_of_week


def parse_azure_datetime(date_string):
    """
    Parse Azure DevOps datetime string to datetime object.

    Args:
        date_string: ISO 8601 datetime string from Azure DevOps

    Returns:
        datetime: Parsed datetime object, or None if parsing fails
    """
    if not date_string:
        return None

    try:
        return parser.isoparse(date_string.replace('Z', '+00:00'))
    except (ValueError, AttributeError):
        return None


def format_duration(seconds):
    """
    Convert seconds to human-readable duration.

    Args:
        seconds: Duration in seconds

    Returns:
        str: Formatted duration (e.g., "1h 23m", "45m 12s")
    """
    if not seconds:
        return "0s"

    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0 and hours == 0:  # Only show seconds if less than an hour
        parts.append(f"{secs}s")

    return " ".join(parts) if parts else "0s"


def calculate_percentage(part, total):
    """
    Calculate percentage safely, handling division by zero.

    Args:
        part: Numerator
        total: Denominator

    Returns:
        float: Percentage rounded to 1 decimal place
    """
    if not total or total == 0:
        return 0.0
    return round((part / total) * 100, 1)


def format_date(dt):
    """
    Format datetime for display in reports.

    Args:
        dt: datetime object

    Returns:
        str: Formatted date string
    """
    if not dt:
        return "N/A"

    if isinstance(dt, str):
        dt = parse_azure_datetime(dt)

    if not dt:
        return "N/A"

    return dt.strftime("%Y-%m-%d %H:%M:%S")
