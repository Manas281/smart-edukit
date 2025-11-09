from .ai_router import HybridAIGenerator
from .enhanced_templates import EnhancedTemplateSystem
import hashlib

class SmartLessonGenerator:
    def __init__(self):
        self.ai_router = HybridAIGenerator()
        self.templates = EnhancedTemplateSystem()
        self.content_cache = {}
        self.force_templates = True  # TEMPORARY: Force templates only
        
    def generate_lesson_content(self, topic_name, content_type, difficulty):
        # TEMPORARY: Use only templates to ensure accuracy
        if self.force_templates:
            print(f"🔧 USING TEMPLATES ONLY for: {topic_name}")
            return self.templates.generate_enhanced_content(topic_name, content_type, difficulty)
        
        # Original code below (commented out for now)
        cache_key = f"{topic_name}_{content_type}_{difficulty}"
        cache_hash = hashlib.md5(cache_key.encode()).hexdigest()
        
        if cache_hash in self.content_cache:
            print("✓ Using cached content")
            return self.content_cache[cache_hash]
        
        print(f"🔄 Generating new content for: {topic_name} ({content_type})")
        content = self.ai_router.generate_content(topic_name, content_type, difficulty)
        
        if len(self.content_cache) > 50:
            self.content_cache.clear()
        
        self.content_cache[cache_hash] = content
        return content
    
    def set_mode(self, mode):
        """Allow manual mode selection"""
        self.ai_router.set_mode(mode)
    
    def get_mode(self):
        """Get current mode"""
        return self.ai_router.current_mode
    
    def clear_cache(self):
        """Clear content cache"""
        self.content_cache.clear()
        print("Content cache cleared")
    
    def set_force_templates(self, force):
        """Temporarily force template-only mode"""
        self.force_templates = force
        print(f"Template-only mode: {force}")

# Global instance
lesson_gen = SmartLessonGenerator()