import sys
import os
sys.path.append(os.path.dirname(__file__))

from ai_tutor.lesson_generator import lesson_gen
from ai_tutor.question_generator import question_gen

def debug_content_generation():
    print("🔍 DEBUGGING CONTENT GENERATION\n")
    
    test_topics = ['Algebra Basics', 'Linear Equations', 'Python Programming']
    
    for topic in test_topics:
        print(f"\n{'='*60}")
        print(f"Testing: {topic}")
        print(f"{'='*60}")
        
        # Test lesson generation
        print(f"\n📚 LESSON GENERATION:")
        lesson = lesson_gen.generate_lesson_content(topic, "explanation", 3)
        print(f"Content length: {len(lesson)} characters")
        print(f"First 200 chars: {lesson[:200]}...")
        
        # Check if content mentions the topic
        if topic.lower() in lesson.lower():
            print("✅ Content is relevant to topic")
        else:
            print("❌ Content is NOT relevant to topic!")
        
        # Test question generation
        print(f"\n❓ QUESTION GENERATION:")
        questions = question_gen.generate_questions(topic, count=2)
        if questions:
            for i, q in enumerate(questions, 1):
                print(f"Q{i}: {q['question_text'][:80]}...")
                if topic.lower() in q['question_text'].lower():
                    print("   ✅ Question is relevant")
                else:
                    print("   ❌ Question is NOT relevant!")
        else:
            print("No questions generated")

if __name__ == "__main__":
    debug_content_generation()