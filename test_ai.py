import sys
import os
sys.path.append(os.path.dirname(__file__))

from ai_tutor.lesson_generator import lesson_gen
from ai_tutor.question_generator import question_gen

def test_ai_system():
    print("🤖 Testing Hybrid AI System\n")
    
    # Test different modes
    modes = ['auto', 'online', 'offline']
    
    for mode in modes:
        print(f"\n{'='*50}")
        print(f"Testing {mode.upper()} mode")
        print(f"{'='*50}")
        
        lesson_gen.set_mode(mode)
        
        # Test lesson generation
        print(f"\n📚 Lesson Generation Test:")
        try:
            lesson = lesson_gen.generate_lesson_content("Python Programming", "explanation", 5)
            if lesson:
                print(f"✓ Success: {lesson[:100]}...")
            else:
                print("✗ Failed: No content generated")
        except Exception as e:
            print(f"✗ Error: {e}")
        
        # Test question generation  
        print(f"\n❓ Question Generation Test:")
        try:
            questions = question_gen.generate_questions("Algebra Basics", count=2)
            if questions:
                for i, q in enumerate(questions, 1):
                    print(f"Q{i}: {q['question_text'][:50]}...")
            else:
                print("No questions generated")
        except Exception as e:
            print(f"✗ Error: {e}")
        
        print(f"\n✅ {mode.upper()} mode test completed")

if __name__ == "__main__":
    test_ai_system()