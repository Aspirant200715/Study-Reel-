# examples/simple_test.py
"""
Simple test script for quick verification
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.animator import EducationalAnimator

def main():
    print("🎓 Simple Educational Animator Test")
    print("=" * 40)
    
    # Test with a simple concept
    animator = EducationalAnimator()
    
    test_concept = "Show a circle transforming into a square with color change"
    print(f"Testing: '{test_concept}'")
    
    video_path, plan = animator.generate(test_concept)
    
    if video_path:
        print(f"✅ Success! Video created: {video_path}")
        print(f"📋 Animation plan has {len(plan.get('objects', []))} objects")
        print(f"🎬 And {len(plan.get('animations', []))} animations")
    else:
        print("❌ Test failed")

if __name__ == "__main__":
    main()