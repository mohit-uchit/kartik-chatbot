import re
import os
from typing import List, Dict

def validate_api_key(api_key: str) -> bool:
    """
    Validate OpenAI API key format
    
    Args:
        api_key: API key to validate
        
    Returns:
        True if format is valid
    """
    if not api_key:
        return False
    
    # OpenAI API keys typically start with 'sk-' and are 51 characters long
    pattern = r'^sk-[A-Za-z0-9]{48}$'
    return bool(re.match(pattern, api_key))

def truncate_text(text: str, max_length: int = 200) -> str:
    """
    Truncate text to specified length with ellipsis
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."

def format_source_attribution(sources: List[str]) -> str:
    """
    Format source attribution for display
    
    Args:
        sources: List of source types
        
    Returns:
        Formatted source string
    """
    if not sources:
        return "Unknown"
    
    unique_sources = list(set(sources))
    
    if len(unique_sources) == 1:
        return unique_sources[0]
    else:
        return ", ".join(unique_sources)

def clean_filename(filename: str) -> str:
    """
    Clean filename for safe file operations
    
    Args:
        filename: Original filename
        
    Returns:
        Cleaned filename
    """
    # Remove or replace unsafe characters
    cleaned = re.sub(r'[<>:"/\\|?*]', '_', filename)
    cleaned = re.sub(r'[^\w\s\-_\.]', '', cleaned)
    cleaned = re.sub(r'\s+', '_', cleaned)
    
    return cleaned.strip('_')

def get_file_extension(filename: str) -> str:
    """
    Get file extension from filename
    
    Args:
        filename: Filename
        
    Returns:
        File extension (without dot)
    """
    return os.path.splitext(filename)[1].lower().lstrip('.')

def format_confidence_score(confidence: float) -> str:
    """
    Format confidence score for display
    
    Args:
        confidence: Confidence score (0-1)
        
    Returns:
        Formatted confidence string
    """
    percentage = int(confidence * 100)
    
    if percentage >= 90:
        return f"High ({percentage}%)"
    elif percentage >= 70:
        return f"Medium ({percentage}%)"
    else:
        return f"Low ({percentage}%)"

def estimate_reading_time(text: str) -> int:
    """
    Estimate reading time in seconds
    
    Args:
        text: Text to analyze
        
    Returns:
        Estimated reading time in seconds
    """
    # Average reading speed: 200 words per minute
    word_count = len(text.split())
    minutes = word_count / 200
    return max(int(minutes * 60), 5)  # Minimum 5 seconds

def create_safe_directory(directory_path: str) -> bool:
    """
    Create directory if it doesn't exist
    
    Args:
        directory_path: Path to create
        
    Returns:
        True if successful
    """
    try:
        os.makedirs(directory_path, exist_ok=True)
        return True
    except Exception as e:
        print(f"Error creating directory {directory_path}: {str(e)}")
        return False
