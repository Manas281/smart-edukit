import random
from .ai_router import HybridAIGenerator

class SmartQuestionGenerator:
    def __init__(self):
        self.ai_router = HybridAIGenerator()
        self.question_templates = self.load_question_templates()
        
    def generate_questions(self, topic_name, difficulty=3, count=5):
        """Generate questions using hybrid approach - ensure we always return questions"""
        print(f"🔄 Generating {count} questions about '{topic_name}' (difficulty: {difficulty})")
        
        # Try AI generation first
        ai_questions = self.try_ai_question_generation(topic_name, count, difficulty)
        if ai_questions and len(ai_questions) >= count:
            print(f"✓ AI generated {len(ai_questions)} questions")
            return ai_questions[:count]
        
        # Fallback to template-based questions
        template_questions = self.generate_template_questions(topic_name, count, difficulty)
        if template_questions and len(template_questions) >= count:
            print(f"✓ Templates generated {len(template_questions)} questions")
            return template_questions[:count]
        
        # Final fallback - generate basic questions no matter what
        print("⚠️ Using fallback question generation")
        return self.generate_basic_fallback_questions(topic_name, count, difficulty)
    
    def generate_basic_fallback_questions(self, topic_name, count, difficulty):
        """Generate basic fallback questions that always work"""
        questions = []
        question_types = [
            {
                'text': f"What is the most important concept in {topic_name}?",
                'options': [
                    'Understanding fundamental principles',
                    'Memorizing all formulas', 
                    'Avoiding practical applications',
                    'Focusing only on theory'
                ],
                'correct': 0,
                'explanation': f'The most important aspect of {topic_name} is understanding the fundamental principles and how they apply to different situations.'
            },
            {
                'text': f"How would you apply {topic_name} concepts in real-world scenarios?",
                'options': [
                    'By solving practical problems and analyzing situations',
                    'Only in academic settings',
                    'By avoiding real-world applications',
                    'Through memorization alone'
                ],
                'correct': 0,
                'explanation': f'{topic_name} concepts are most valuable when applied to solve practical problems and analyze real-world situations.'
            },
            {
                'text': f"What is the best approach to learning {topic_name}?",
                'options': [
                    'Practice regularly and build understanding gradually',
                    'Cram all information at once',
                    'Avoid practicing problems',
                    'Focus only on theoretical aspects'
                ],
                'correct': 0,
                'explanation': 'The most effective learning approach involves regular practice and building understanding step by step.'
            },
            {
                'text': f"What makes {topic_name} an important subject to study?",
                'options': [
                    'It develops critical thinking and problem-solving skills',
                    'It is only useful for exams',
                    'It has no practical applications',
                    'It is the easiest subject'
                ],
                'correct': 0,
                'explanation': f'{topic_name} helps develop essential skills like critical thinking, analysis, and problem-solving that are valuable in many areas.'
            },
            {
                'text': f"How do different concepts in {topic_name} relate to each other?",
                'options': [
                    'They build upon each other and form a coherent system',
                    'They are completely independent',
                    'They contradict each other',
                    'They have no relationships'
                ],
                'correct': 0,
                'explanation': f'Concepts in {topic_name} typically build upon each other and form an interconnected system of knowledge.'
            }
        ]
        
        for i in range(min(count, len(question_types))):
            q_type = question_types[i]
            questions.append({
                'id': i + 1,
                'question_text': q_type['text'],
                'option_a': q_type['options'][0],
                'option_b': q_type['options'][1],
                'option_c': q_type['options'][2],
                'option_d': q_type['options'][3],
                'correct_answer': ['A', 'B', 'C', 'D'][q_type['correct']],
                'explanation': q_type['explanation'],
                'difficulty_level': difficulty
            })
        
        return questions
    
    def try_ai_question_generation(self, topic_name, count, difficulty):
        """Try AI-based question generation"""
        try:
            prompt = f"""
            Create {count} multiple-choice questions about '{topic_name}' for students at difficulty level {difficulty}/10.
            
            For each question, provide:
            1. A clear, well-formulated question text
            2. Four options labeled A, B, C, D
            3. The correct answer (just the letter A, B, C, or D)
            4. A brief explanation of why the answer is correct
            
            Format each question like this:
            Q: [Question text]
            A: [Option A]
            B: [Option B] 
            C: [Option C]
            D: [Option D]
            Answer: [Correct letter]
            Explanation: [Brief explanation]
            """
            
            # Use the same AI router as lessons
            response = self.ai_router.generate_content(topic_name, "practice", difficulty)
            
            if response:
                return self.parse_ai_questions(response, count)
                
        except Exception as e:
            print(f"AI question generation failed: {e}")
        
        return None
    
    def parse_ai_questions(self, response, count):
        """Simple AI response parsing"""
        questions = []
        lines = response.split('\n')
        
        current_question = {}
        for line in lines:
            line = line.strip()
            
            if line.startswith('Q:') or line.startswith('Question:'):
                if current_question and len(current_question) >= 6:
                    questions.append(current_question)
                current_question = {
                    'question_text': line.replace('Q:', '').replace('Question:', '').strip(),
                    'id': len(questions) + 1
                }
            elif line.startswith('A:') and 'option_a' not in current_question:
                current_question['option_a'] = line.replace('A:', '').strip()
            elif line.startswith('B:') and 'option_b' not in current_question:
                current_question['option_b'] = line.replace('B:', '').strip()
            elif line.startswith('C:') and 'option_c' not in current_question:
                current_question['option_c'] = line.replace('C:', '').strip()
            elif line.startswith('D:') and 'option_d' not in current_question:
                current_question['option_d'] = line.replace('D:', '').strip()
            elif line.startswith('Answer:') and 'correct_answer' not in current_question:
                current_question['correct_answer'] = line.replace('Answer:', '').strip().upper()
            elif line.startswith('Explanation:') and 'explanation' not in current_question:
                current_question['explanation'] = line.replace('Explanation:', '').strip()
        
        # Add the last question if complete
        if current_question and len(current_question) >= 6:
            questions.append(current_question)
        
        return questions if len(questions) >= count else None
    
    def generate_template_questions(self, topic_name, count, difficulty):
        """Fallback template-based questions"""
        questions = []
        for i in range(count):
            question = self.create_template_question(topic_name, difficulty, i+1)
            if question:
                questions.append(question)
        
        return questions if questions else None
    
    def create_template_question(self, topic_name, difficulty, number):
        """Create a question using templates"""
        question_types = ['concept', 'application', 'analysis', 'synthesis']
        q_type = random.choice(question_types)
        
        if q_type == 'concept':
            return {
                'id': number,
                'question_text': f"What is the fundamental concept behind {topic_name}?",
                'option_a': 'Understanding basic principles and relationships',
                'option_b': 'Memorizing formulas and equations',
                'option_c': 'Following step-by-step procedures', 
                'option_d': 'Analyzing complex data patterns',
                'correct_answer': 'A',
                'explanation': f'The core concept of {topic_name} involves understanding fundamental principles and how they relate to each other.',
                'difficulty_level': difficulty
            }
        elif q_type == 'application':
            return {
                'id': number,
                'question_text': f"How is {topic_name} typically applied in practice?",
                'option_a': 'To solve real-world problems and scenarios',
                'option_b': 'Only in theoretical academic settings',
                'option_c': 'For memorization and recall exercises',
                'option_d': 'In isolated laboratory conditions only',
                'correct_answer': 'A',
                'explanation': f'{topic_name} is most valuable when applied to solve practical problems and understand real-world scenarios.',
                'difficulty_level': difficulty
            }
        elif q_type == 'analysis':
            return {
                'id': number,
                'question_text': f"What is the most important aspect to understand about {topic_name}?",
                'option_a': 'The underlying principles and relationships',
                'option_b': 'The historical development of the concept',
                'option_c': 'All the technical terminology',
                'option_d': 'The most complex applications',
                'correct_answer': 'A',
                'explanation': f'Understanding the fundamental principles and relationships is crucial for mastering {topic_name}.',
                'difficulty_level': difficulty
            }
        else:  # synthesis
            return {
                'id': number,
                'question_text': f"How does {topic_name} connect to other areas of knowledge?",
                'option_a': 'It builds foundational skills used in many disciplines',
                'option_b': 'It is completely isolated from other subjects',
                'option_c': 'It only relates to very specific fields',
                'option_d': 'It contradicts principles from other areas',
                'correct_answer': 'A',
                'explanation': f'{topic_name} provides foundational knowledge and skills that are applicable across many different disciplines and real-world situations.',
                'difficulty_level': difficulty
            }
    
    def load_question_templates(self):
        """Load question templates"""
        return {
            'multiple_choice': [
                {
                    'template': "What is the main concept behind {topic}?",
                    'options': ["{correct}", "{wrong1}", "{wrong2}", "{wrong3}"],
                    'explanation': "The correct answer is {correct} because {reason}."
                }
            ]
        }

# Global instance
question_gen = SmartQuestionGenerator()