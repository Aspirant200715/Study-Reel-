# src/main.py
"""
Main entry point for Educational Animation Generator
"""

import sys
import os

# Add the parent directory to path so we can import from src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.animator import EducationalAnimator

def main():
    """Command line interface for the animator"""
    print("🎓 Educational Animation Generator")
    print("=" * 40)
    
    if len(sys.argv) > 1:
        # Get concept from command line argument
        concept = " ".join(sys.argv[1:])
    else:
        # Interactive input
        concept = input("Enter educational concept: ")
    
    if not concept.strip():
        print("❌ Please provide a concept description")
        return
    
    # Create animator and generate
    animator = EducationalAnimator()
    video_path, plan = animator.generate(concept)
    
    if video_path:
        print(f"\n🎉 Animation created successfully!")
        print(f"📁 Video file: {video_path}")
        print(f"📋 Objects created: {len(plan.get('objects', []))}")
        print(f"🎬 Animations: {len(plan.get('animations', []))}")
    else:
        print("\n❌ Failed to create animation")

if __name__ == "__main__":
    main()