import requests
import torch
import json
import time
import random
from config import ai_config

class HybridAIGenerator:
    def __init__(self):
        self.online_available = True
        self.local_models_loaded = False
        self.current_mode = ai_config.mode
        self.request_count = 0
        
    def generate_content(self, topic_name, content_type, difficulty):
        """Main entry point with topic validation"""
        print(f"🔄 Generating {content_type} for '{topic_name}' (difficulty: {difficulty})")
        
        # Validate topic name first
        if not self.is_valid_topic(topic_name):
            print(f"⚠️ Topic '{topic_name}' may be invalid, using templates")
            return self.enhanced_template_fallback(topic_name, content_type, difficulty)
        
        # 1. Try free online APIs first
        if self.online_available and self.current_mode in ['auto', 'online']:
            print("Trying free online APIs...")
            online_content = self.try_free_apis(topic_name, content_type, difficulty)
            if online_content and self.is_relevant_content(online_content, topic_name):
                print("✓ Online API success - content is relevant")
                return online_content
            else:
                print("✗ Online API failed or irrelevant content")
        
        # 2. Try local models
        if self.current_mode in ['auto', 'offline']:
            print("Trying local models...")
            local_content = self.try_local_models(topic_name, content_type, difficulty)
            if local_content and self.is_relevant_content(local_content, topic_name):
                print("✓ Local model success - content is relevant")
                return local_content
            else:
                print("✗ Local model failed or irrelevant content")
        
        # 3. Enhanced template fallback (most reliable)
        print("Using enhanced templates...")
        return self.enhanced_template_fallback(topic_name, content_type, difficulty)
    
    def is_valid_topic(self, topic_name):
        """Basic topic validation"""
        if not topic_name or len(topic_name.strip()) < 2:
            return False
        
        # Check for obviously invalid topics
        invalid_indicators = ['test', 'undefined', 'null', 'none', '']
        if any(indicator in topic_name.lower() for indicator in invalid_indicators):
            return False
            
        return True
    
    def is_relevant_content(self, content, topic_name):
        """Check if generated content is actually about the topic"""
        if not content or len(content.strip()) < 50:
            return False
        
        content_lower = content.lower()
        topic_lower = topic_name.lower()
        
        # Check if content mentions the topic
        if topic_lower not in content_lower:
            print(f"⚠️ Content doesn't mention topic '{topic_name}'")
            return False
        
        # Check for common AI errors
        error_patterns = [
            'i cannot', 'i am not', 'as an ai', 'model is loading',
            'error', 'unavailable', 'loading', 'i don\'t know'
        ]
        
        if any(pattern in content_lower for pattern in error_patterns):
            return False
        
        return True
    
    def build_prompt(self, topic_name, content_type, difficulty):
        """Build SPECIFIC, focused prompts to prevent off-topic responses"""
        difficulty_text = self.get_difficulty_text(difficulty)
        
        # VERY SPECIFIC prompts to force relevant responses
        prompts = {
            'explanation': f"""
            Create an educational explanation EXCLUSIVELY about '{topic_name}' for {difficulty_text} students.
            
            REQUIREMENTS:
            - Focus ONLY on {topic_name}, no other topics
            - Explain core concepts clearly
            - Use simple, engaging language
            - Provide practical insights
            - Structure logically with clear sections
            
            CONTENT MUST BE ABOUT: {topic_name}
            DO NOT discuss unrelated topics like programming, physics, or other subjects.
            """,
            
            'example': f"""
            Provide practical examples EXCLUSIVELY about '{topic_name}' for {difficulty_text} students.
            
            REQUIREMENTS:
            - Examples must demonstrate {topic_name} concepts
            - Show 2-3 real applications
            - Explain how each example relates to {topic_name}
            - Keep examples relevant and educational
            
            EXAMPLES MUST BE ABOUT: {topic_name}
            DO NOT provide examples from unrelated subjects.
            """,
            
            'practice': f"""
            Create practice exercises EXCLUSIVELY about '{topic_name}' for {difficulty_text} level.
            
            REQUIREMENTS:
            - Problems must apply {topic_name} concepts
            - Include 2-3 problems with varying difficulty
            - Provide guidance on solving approach
            - Focus on applying {topic_name} principles
            
            PROBLEMS MUST BE ABOUT: {topic_name}
            DO NOT create problems from other subjects.
            """,
            
            'summary': f"""
            Create a concise summary EXCLUSIVELY about '{topic_name}' key points.
            
            REQUIREMENTS:
            - Highlight {topic_name}'s most important concepts
            - Use clear structure and bullet points
            - Focus on {topic_name}'s core principles
            - Make it memorable and educational
            
            SUMMARY MUST BE ABOUT: {topic_name}
            DO NOT summarize unrelated topics.
            """
        }
        
        return prompts.get(content_type, f"Create educational content EXCLUSIVELY about {topic_name} for {difficulty_text} students. Focus only on {topic_name} concepts.")

    # ... rest of your existing methods stay the same ...
    def try_free_apis(self, topic_name, content_type, difficulty):
        """Try multiple free online endpoints"""
        for endpoint in ai_config.free_endpoints:
            try:
                print(f"  Trying {endpoint['name']}...")
                content = self.call_free_endpoint(endpoint, topic_name, content_type, difficulty)
                if content and len(content.strip()) > 50 and self.is_relevant_content(content, topic_name):
                    return content
            except Exception as e:
                print(f"  Endpoint {endpoint['name']} failed: {str(e)[:100]}...")
                continue
        
        self.online_available = False
        return None
    
    def call_free_endpoint(self, endpoint, topic_name, content_type, difficulty):
        """Call a specific free API endpoint"""
        prompt = self.build_prompt(topic_name, content_type, difficulty)
        
        if endpoint['name'] == 'huggingface':
            return self.call_huggingface(endpoint, prompt)
        elif endpoint['name'] == 'pawankrd':
            return self.call_pawankrd(endpoint, prompt)
        else:
            return self.call_generic_endpoint(endpoint, prompt)
    
    def call_huggingface(self, endpoint, prompt):
        """Hugging Face Inference API"""
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 400,
                "temperature": 0.7,
                "do_sample": True,
                "return_full_text": False
            }
        }
        
        response = requests.post(
            endpoint['url'],
            headers=endpoint['headers'],
            json=payload,
            timeout=ai_config.timeout
        )
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', '')
        return None
    
    def call_pawankrd(self, endpoint, prompt):
        """PawanKRD free API"""
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": "You are a helpful tutor that creates accurate educational content. Always stay on topic."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 500
        }
        
        response = requests.post(
            endpoint['url'],
            headers=endpoint['headers'],
            json=payload,
            timeout=ai_config.timeout
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        return None
    
    def call_generic_endpoint(self, endpoint, prompt):
        """Generic endpoint handler"""
        try:
            response = requests.post(
                endpoint['url'],
                headers=endpoint.get('headers', {}),
                json={"inputs": prompt},
                timeout=ai_config.timeout
            )
            if response.status_code == 200:
                return response.text
        except:
            pass
        return None
    
    def try_local_models(self, topic_name, content_type, difficulty):
        """Try local model generation"""
        try:
            from .local_models import LocalModelManager
            local_mgr = LocalModelManager()
            
            prompt = self.build_prompt(topic_name, content_type, difficulty)
            content = local_mgr.generate_local_content(prompt, max_tokens=300)
            
            # Clean up
            local_mgr.clear_memory()
            
            return content if content and len(content) > 30 else None
            
        except Exception as e:
            print(f"Local model error: {e}")
            return None
    
    def enhanced_template_fallback(self, topic_name, content_type, difficulty):
        """Enhanced template-based fallback"""
        from .enhanced_templates import EnhancedTemplateSystem
        templates = EnhancedTemplateSystem()
        return templates.generate_enhanced_content(topic_name, content_type, difficulty)
    
    def get_difficulty_text(self, difficulty):
        """Convert numeric difficulty to text"""
        if difficulty <= 3:
            return "beginner"
        elif difficulty <= 7:
            return "intermediate"
        else:
            return "advanced"
    
    def set_mode(self, mode):
        """Change operation mode"""
        valid_modes = ['auto', 'online', 'offline']
        if mode in valid_modes:
            self.current_mode = mode
            print(f"AI mode set to: {mode}")
        else:
            print(f"Invalid mode. Use: {valid_modes}")