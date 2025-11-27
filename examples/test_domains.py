# examples/test_domains.py
"""
Test the Educational Animator with various educational domains
"""

import sys
import os
import time

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.animator import EducationalAnimator

def test_single_concept(concept: str, domain: str = "General"):
    """Test a single educational concept"""
    print(f"🧪 Testing {domain}: '{concept}'")
    
    animator = EducationalAnimator()
    start_time = time.time()
    
    try:
        video_path, plan = animator.generate(concept)
        end_time = time.time()
        
        if video_path and os.path.exists(video_path):
            print(f"   ✅ SUCCESS - {end_time - start_time:.1f}s")
            print(f"   📁 Video: {os.path.basename(video_path)}")
            print(f"   📊 Objects: {len(plan.get('objects', []))}, Animations: {len(plan.get('animations', []))}")
            return True
        else:
            print(f"   ❌ FAILED - {end_time - start_time:.1f}s")
            return False
            
    except Exception as e:
        print(f"   💥 ERROR: {e}")
        return False

def comprehensive_domain_test():
    """Test animator with multiple educational domains"""
    test_cases = [
        # Mathematics
        ("Mathematics", "Show Pythagoras theorem with growing squares on a right triangle"),
        ("Mathematics", "Visualize the area of a circle with radius increasing"),
        ("Mathematics", "Demonstrate fraction addition using pie charts"),
        
        # Computer Science
        ("Computer Science", "Show bubble sort algorithm with array [5, 3, 8, 1, 2]"),
        ("Computer Science", "Visualize binary search on sorted list [1, 3, 5, 7, 9]"),
        ("Computer Science", "Demonstrate stack data structure with push and pop operations"),
        
        # Physics
        ("Physics", "Show projectile motion at 45 degree angle with 20 m/s initial velocity"),
        ("Physics", "Demonstrate simple harmonic motion with spring and mass"),
        ("Physics", "Visualize magnetic field lines around a bar magnet"),
        
        # Biology
        ("Biology", "Explain photosynthesis with sun, plant, CO2 and O2"),
        ("Biology", "Show DNA double helix structure with base pairs"),
        ("Biology", "Demonstrate human digestive system process"),
        
        # Chemistry
        ("Chemistry", "Show water molecule H2O with atoms and bonds"),
        ("Chemistry", "Demonstrate chemical reaction between acid and base"),
        ("Chemistry", "Visualize periodic table with element groups"),
        
        # General
        ("General", "Explain the water cycle with evaporation and precipitation"),
        ("General", "Show timeline of ancient civilizations"),
        ("General", "Demonstrate how a lever works as a simple machine")
    ]
    
    print("🎓 Comprehensive Educational Animator Test")
    print("=" * 60)
    
    results = {}
    for domain, concept in test_cases:
        if domain not in results:
            results[domain] = {"success": 0, "total": 0}
        
        success = test_single_concept(concept, domain)
        results[domain]["total"] += 1
        if success:
            results[domain]["success"] += 1
        
        print()  # Empty line between tests
    
    # Print summary
    print("📊 TEST SUMMARY")
    print("=" * 60)
    for domain, stats in results.items():
        success_rate = (stats["success"] / stats["total"]) * 100
        print(f"{domain:20} {stats['success']}/{stats['total']} ({success_rate:.1f}%)")

def quick_demo():
    """Quick demo with 3 representative examples"""
    demo_concepts = [
        "Show Pythagoras theorem with growing squares",
        "Visualize bubble sort algorithm with 5 numbers", 
        "Explain photosynthesis with sun and plant"
    ]
    
    print("🚀 Quick Demo - Educational Animator")
    print("=" * 50)
    
    animator = EducationalAnimator()
    
    for i, concept in enumerate(demo_concepts, 1):
        print(f"\n{i}. Testing: '{concept}'")
        video, plan = animator.generate(concept)
        
        if video:
            print(f"   ✅ Demo {i} successful!")
            print(f"   📁 {os.path.basename(video)}")
        else:
            print(f"   ❌ Demo {i} failed")

if __name__ == "__main__":
    # Run quick demo by default
    quick_demo()
    
    # Uncomment to run comprehensive test
    # print("\n" + "="*60)
    # comprehensive_domain_test()