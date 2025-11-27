# src/utils.py
"""
Utility functions for the Educational Animation Generator
"""

import os
import json
from typing import Dict, Any

def ensure_directory(path: str) -> None:
    """Ensure a directory exists, create if it doesn't"""
    os.makedirs(path, exist_ok=True)

def save_animation_plan(plan: Dict[str, Any], filename: str) -> str:
    """Save animation plan as JSON file"""
    ensure_directory("../outputs")
    filepath = f"../outputs/{filename}.json"
    
    with open(filepath, 'w') as f:
        json.dump(plan, f, indent=2)
    
    return filepath

def load_animation_plan(filename: str) -> Dict[str, Any]:
    """Load animation plan from JSON file"""
    filepath = f"../outputs/{filename}.json"
    
    with open(filepath, 'r') as f:
        return json.load(f)

def clean_filename(text: str) -> str:
    """Convert text to safe filename"""
    import re
    # Remove special characters and replace spaces with underscores
    cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', text)
    # Limit length
    return cleaned[:50]

def get_video_duration(video_path: str) -> float:
    """Get duration of video file in seconds (placeholder)"""
    # In a real implementation, you'd use a library like moviepy
    return 5.0  # Default estimate