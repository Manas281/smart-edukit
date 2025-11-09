import random

class EnhancedTemplateSystem:
    def __init__(self):
        self.knowledge_graph = self.build_knowledge_graph()
        
    def build_knowledge_graph(self):
        """Enhanced topic relationships with detailed content"""
        return {
            'algebra': {
                'description': 'Mathematics dealing with symbols and rules for manipulating those symbols',
                'subtopics': {
                    'basic algebra': ['variables', 'expressions', 'equations', 'operations'],
                    'linear equations': ['solving equations', 'graphing lines', 'slope-intercept form'],
                    'quadratic equations': ['factoring', 'quadratic formula', 'graphing parabolas'],
                    'polynomials': ['addition', 'subtraction', 'multiplication', 'factoring'],
                    'functions': ['domain', 'range', 'graphing', 'transformations']
                },
                'examples': {
                    'basic algebra': 'Solve for x: 2x + 5 = 13',
                    'linear equations': 'Graph the equation y = 2x + 3',
                    'quadratic equations': 'Solve x² + 5x + 6 = 0'
                }
            },
            'geometry': {
                'description': 'Mathematics concerned with properties and relations of points, lines, surfaces, solids',
                'subtopics': {
                    'basic geometry': ['points', 'lines', 'angles', 'shapes'],
                    'triangles': ['types', 'angles', 'pythagorean theorem'],
                    'circles': ['radius', 'diameter', 'circumference', 'area'],
                    'coordinate geometry': ['distance formula', 'midpoint formula', 'slope']
                }
            },
            'calculus': {
                'description': 'Mathematics dealing with continuous change',
                'subtopics': {
                    'limits': ['definition', 'evaluation', 'continuity'],
                    'derivatives': ['rules', 'applications', 'optimization'],
                    'integrals': ['definite', 'indefinite', 'applications']
                }
            },
            'physics': {
                'description': 'Natural science that studies matter, its motion and behavior through space and time',
                'subtopics': {
                    'mechanics': ['kinematics', 'dynamics', 'energy', 'momentum'],
                    'thermodynamics': ['laws', 'heat transfer', 'entropy'],
                    'electricity': ['circuits', 'magnetism', 'electromagnetic waves']
                }
            },
            'chemistry': {
                'description': 'Scientific discipline involved with elements and compounds',
                'subtopics': {
                    'atomic structure': ['atoms', 'elements', 'periodic table'],
                    'chemical reactions': ['balancing equations', 'types of reactions'],
                    'organic chemistry': ['hydrocarbons', 'functional groups']
                }
            },
            'programming': {
                'description': 'Process of designing and building executable computer programs',
                'subtopics': {
                    'basic programming': ['variables', 'data types', 'control structures'],
                    'functions': ['definition', 'parameters', 'return values'],
                    'data structures': ['arrays', 'lists', 'dictionaries'],
                    'algorithms': ['sorting', 'searching', 'optimization']
                }
            }
        }
    
    def generate_enhanced_content(self, topic_name, content_type, difficulty):
        """Smart template-based generation with proper topic handling"""
        category = self.categorize_topic(topic_name)
        topic_data = self.get_topic_data(topic_name, category)
        
        if content_type == 'explanation':
            return self.generate_comprehensive_explanation(topic_name, category, topic_data, difficulty)
        elif content_type == 'example':
            return self.generate_detailed_examples(topic_name, category, topic_data, difficulty)
        elif content_type == 'practice':
            return self.generate_practice_problems(topic_name, category, topic_data, difficulty)
        else:  # summary
            return self.generate_comprehensive_summary(topic_name, category, topic_data, difficulty)
    
    def generate_comprehensive_explanation(self, topic_name, category, topic_data, difficulty):
        """Generate comprehensive explanation covering multiple subtopics"""
        
        if topic_data and 'subtopics' in topic_data:
            # Build comprehensive explanation with multiple subtopics
            explanation = f"""# Comprehensive Guide to {topic_name}

{topic_data.get('description', f'{topic_name} is an important topic in {category} that involves multiple key concepts.')}

## Core Concepts:

"""
            
            # Add each subtopic with description
            for subtopic_name, subtopic_items in topic_data['subtopics'].items():
                explanation += f"### {subtopic_name.title()}\n"
                explanation += f"In {subtopic_name}, you'll learn about: {', '.join(subtopic_items)}.\n\n"
            
            explanation += f"""
## Learning Approach:
1. Start with the basic concepts and build gradually
2. Practice regularly with different types of problems
3. Connect concepts to real-world applications
4. Review and reinforce your understanding

**Remember**: Mastering {topic_name} requires understanding how these different concepts relate to each other."""
            
            return explanation
        
        # Fallback for unknown topics
        return f"""# Understanding {topic_name}

{topic_name} is an important concept that involves multiple key areas of study.

## Key Areas to Focus On:
- Fundamental principles and definitions
- Practical applications and examples  
- Problem-solving techniques
- Connections to related topics

## Learning Strategy:
1. Begin with basic definitions and concepts
2. Work through examples step by step
3. Practice with varied problems
4. Review and consolidate your knowledge

This comprehensive approach will help you build a solid understanding of {topic_name}."""

    def generate_detailed_examples(self, topic_name, category, topic_data, difficulty):
        """Generate multiple detailed examples"""
        
        examples_text = f"""# Practical Examples: {topic_name}

Here are detailed examples that demonstrate key concepts in {topic_name}:

"""
        
        if topic_data and 'examples' in topic_data:
            for example_type, example_content in topic_data['examples'].items():
                examples_text += f"## Example: {example_type.title()}\n"
                examples_text += f"**Problem**: {example_content}\n\n"
                examples_text += f"**Solution Approach**: This demonstrates how to apply {example_type} concepts in {topic_name}. Break down the problem step by step and apply the relevant principles.\n\n"
                examples_text += "**Key Learning**: Understanding this example helps build foundation for more complex problems.\n\n"
        
        # Add generic examples if no specific ones exist
        examples_text += """## Additional Practice Examples:

### Example 1: Basic Application
Apply the fundamental concepts to solve a straightforward problem.

### Example 2: Intermediate Challenge  
Combine multiple concepts to address a more complex scenario.

### Example 3: Real-World Application
See how these concepts apply in practical situations.

**Tip**: Try creating your own examples to test your understanding!"""

        return examples_text

    def generate_practice_problems(self, topic_name, category, topic_data, difficulty):
        """Generate multiple practice problems"""
        
        problems_text = f"""# Practice Problems: {topic_name}

Test your understanding with these practice exercises:

## Problem Set 1: Fundamental Concepts
1. **Basic Problem**: Apply core principles to solve a simple scenario
2. **Definition Practice**: Explain key terms in your own words
3. **Concept Application**: Demonstrate how basic concepts work together

## Problem Set 2: Intermediate Challenges  
4. **Multi-step Problem**: Combine multiple concepts in a single scenario
5. **Analysis Exercise**: Break down a complex situation into components
6. **Comparison Task**: Compare and contrast different approaches

## Problem Set 3: Advanced Applications
7. **Real-world Scenario**: Apply concepts to practical situations
8. **Creative Solution**: Develop your own approach to a challenge
9. **Extension Task**: Explore how concepts connect to advanced topics

**Remember**: The goal is understanding, not just getting answers right!"""

        return problems_text

    def generate_comprehensive_summary(self, topic_name, category, topic_data, difficulty):
        """Generate comprehensive summary"""
        
        summary = f"""# Key Summary: {topic_name}

## Essential Concepts Covered:

"""
        
        if topic_data and 'subtopics' in topic_data:
            for subtopic_name, subtopic_items in topic_data['subtopics'].items():
                summary += f"• **{subtopic_name.title()}**: Includes {', '.join(subtopic_items[:3])}\n"
        
        summary += f"""
## Core Principles:
1. Understand the fundamental relationships
2. Master the basic operations and techniques  
3. Apply concepts to varied situations
4. Build connections between different areas

## Next Steps:
- Practice regularly to reinforce learning
- Explore advanced topics that build on this foundation
- Apply these concepts to real-world problems
- Continue building your knowledge systematically

You now have a solid foundation in {topic_name}!"""

        return summary

    def categorize_topic(self, topic_name):
        """Improved topic categorization"""
        topic_lower = topic_name.lower()
        
        # Direct mapping for common topics
        direct_mapping = {
            'algebra': 'algebra',
            'linear': 'algebra', 
            'quadratic': 'algebra',
            'equation': 'algebra',
            'polynomial': 'algebra',
            'function': 'algebra',
            'geometry': 'geometry',
            'triangle': 'geometry',
            'circle': 'geometry',
            'angle': 'geometry',
            'calculus': 'calculus',
            'derivative': 'calculus',
            'integral': 'calculus',
            'limit': 'calculus',
            'physics': 'physics',
            'force': 'physics',
            'energy': 'physics',
            'motion': 'physics',
            'chemistry': 'chemistry',
            'atomic': 'chemistry',
            'reaction': 'chemistry',
            'element': 'chemistry',
            'programming': 'programming',
            'python': 'programming',
            'code': 'programming',
            'algorithm': 'programming',
            'function': 'programming'
        }
        
        for key, category in direct_mapping.items():
            if key in topic_lower:
                return category
        
        return 'algebra'  # Default category

    def get_topic_data(self, topic_name, category):
        """Get detailed topic data"""
        return self.knowledge_graph.get(category, None)