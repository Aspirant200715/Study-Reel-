"""
Educational Animation Generator - Core Animation Engine

This module provides the main functionality for converting educational text
descriptions into animated videos using Ollama and Manim.
"""

from .animator import EducationalAnimator
from .utils import save_animation_plan, load_animation_plan, clean_filename

__version__ = "1.0.0"
__author__ = "Your Name"
__all__ = [
    'EducationalAnimator',
    'save_animation_plan', 
    'load_animation_plan',
    'clean_filename'
]

# Package initialization
print("🎓 Educational Animator Core Engine loaded")