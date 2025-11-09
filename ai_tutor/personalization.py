# ai_tutor/personalization.py
import random
from config import get_connection

class PersonalizationEngine:
    def __init__(self):
        self.learning_styles = ['visual', 'auditory', 'kinesthetic', 'reading_writing']
    
    def detect_learning_style(self, student_id):
        """Detect student's preferred learning style based on interaction patterns"""
        conn = get_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            
            # Analyze student's interaction patterns
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_interactions,
                    AVG(time_spent) as avg_time,
                    preferred_content_type
                FROM student_interactions 
                WHERE student_id = %s
                GROUP BY preferred_content_type
            """, (student_id,))
            
            patterns = cursor.fetchall()
            cursor.close()
            conn.close()
            
            # Simple detection based on patterns
            if patterns:
                # For now, return a random style (in real app, analyze patterns)
                return random.choice(self.learning_styles)
        
        return 'balanced'
    
    def personalize_content(self, content, learning_style, difficulty):
        """Personalize content based on learning style and difficulty"""
        personalized_content = content.copy()
        
        # Adjust based on learning style
        if learning_style == 'visual':
            personalized_content['explanation'] += "\n\n🎨 **Visual Tip**: Try drawing diagrams or mind maps to visualize this concept."
        elif learning_style == 'auditory':
            personalized_content['explanation'] += "\n\n🎵 **Audio Tip**: Try explaining this concept out loud to reinforce understanding."
        elif learning_style == 'kinesthetic':
            personalized_content['explanation'] += "\n\n👐 **Hands-on Tip**: Use physical objects or gestures to understand this concept."
        elif learning_style == 'reading_writing':
            personalized_content['explanation'] += "\n\n📝 **Writing Tip**: Write summaries or create your own examples to master this."
        
        # Adjust difficulty
        if difficulty < 3:
            # Make explanations more detailed and step-by-step
            personalized_content['explanation'] = "Let's break this down step by step:\n\n" + personalized_content['explanation']
        elif difficulty > 7:
            # Add advanced insights and challenges
            personalized_content['explanation'] += "\n\n💡 **Advanced Insight**: " + self.get_advanced_insight()
        
        return personalized_content
    
    def get_advanced_insight(self):
        """Get advanced insights for high-level students"""
        insights = [
            "Consider how this concept connects to real-world applications.",
            "Think about the historical development of this idea and why it matters.",
            "Explore how this concept might evolve or be challenged in the future.",
            "Consider the philosophical implications behind this mathematical concept."
        ]
        return random.choice(insights)
    
    def recommend_next_topic(self, student_id, current_subject):
        """Recommend the next topic based on student progress"""
        conn = get_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT t.*, sp.proficiency_level
                FROM topics t
                LEFT JOIN student_progress sp ON t.id = sp.topic_id AND sp.student_id = %s
                WHERE t.subject_id = (SELECT id FROM subjects WHERE name = %s)
                ORDER BY t.difficulty_level, sp.proficiency_level ASC
                LIMIT 1
            """, (student_id, current_subject))
            
            recommendation = cursor.fetchone()
            cursor.close()
            conn.close()
            
            return recommendation
        
        return None