"""
SmartEduKit AI - AI Tutor Package
Hybrid AI system for educational content generation
"""

from .lesson_generator import lesson_gen
from .question_generator import question_gen
from .personalization import PersonalizationEngine
from .ai_router import HybridAIGenerator
from .local_models import LocalModelManager
from .enhanced_templates import EnhancedTemplateSystem

__all__ = [
    'lesson_gen',
    'question_gen', 
    'PersonalizationEngine',
    'HybridAIGenerator',
    'LocalModelManager',
    'EnhancedTemplateSystem'
]

# Package version
__version__ = '2.0.0'

# Package description
__description__ = 'Hybrid AI system for educational content generation with online/offline capabilities'

# Print package info when imported
print(f"🤖 SmartEduKit AI Tutor v{__version__} loaded")
print("📚 Available components: lesson_gen, question_gen, PersonalizationEngine")
print("🌐 AI Modes: auto, online, offline")