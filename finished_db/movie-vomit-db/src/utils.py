"""
Utility functions for the Movie Vomit Database
"""
from typing import List


def consolidate_timestamps(timestamps: List[str], tolerance_minutes: int = 3) -> List[str]:
    """
    Consolidate timestamps that are within tolerance_minutes of each other.
    Returns a list of unique timestamps.
    """
    if not timestamps:
        return []
    
    def timestamp_to_seconds(ts: str) -> int:
        """Convert timestamp string to total seconds"""
        parts = ts.split(':')
        try:
            if len(parts) == 2:  # MM:SS format
                return int(parts[0]) * 60 + int(parts[1])
            elif len(parts) == 3:  # HH:MM:SS format
                return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        except (ValueError, IndexError):
            return 0
        return 0
    
    def seconds_to_timestamp(seconds: int) -> str:
        """Convert seconds back to HH:MM:SS format"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    # Convert all timestamps to seconds and remove exact duplicates
    timestamp_seconds = []
    seen = set()
    for ts in timestamps:
        seconds = timestamp_to_seconds(ts)
        if seconds not in seen and seconds > 0:
            timestamp_seconds.append(seconds)
            seen.add(seconds)
    
    # Sort timestamps
    timestamp_seconds.sort()
    
    if not timestamp_seconds:
        return []
    
    # Consolidate timestamps within tolerance
    consolidated = [timestamp_seconds[0]]
    tolerance_seconds = tolerance_minutes * 60
    
    for current in timestamp_seconds[1:]:
        # Check if current timestamp is within tolerance of the last consolidated timestamp
        if current - consolidated[-1] > tolerance_seconds:
            consolidated.append(current)
    
    # Convert back to timestamp format
    return [seconds_to_timestamp(s) for s in consolidated]


def format_file_size(bytes: int) -> str:
    """Format bytes to human-readable file size"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes < 1024.0:
            return f"{bytes:.2f} {unit}"
        bytes /= 1024.0
    return f"{bytes:.2f} TB"
