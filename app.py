from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import mysql.connector
from mysql.connector import Error
import hashlib
import os
import json
import random
from config import get_connection

# Initialize Smart AI components
from ai_tutor.lesson_generator import lesson_gen
from ai_tutor.question_generator import question_gen
from ai_tutor.personalization import PersonalizationEngine

app = Flask(__name__)
app.secret_key = 'smartedukit-ai-secret-2024'

# Initialize personalization engine
personalization_engine = PersonalizationEngine()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(stored_password, provided_password):
    return stored_password == hash_password(provided_password)

# Authentication Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM students WHERE username = %s", (username,))
            user = cursor.fetchone()
            
            if user and verify_password(user['password_hash'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['full_name'] = user['full_name']
                session['learning_style'] = user.get('learning_style', 'balanced')
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password', 'error')
            
            cursor.close()
            conn.close()
        else:
            flash('Database connection error', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        full_name = request.form.get('full_name', '')
        learning_style = request.form.get('learning_style', 'balanced')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters', 'error')
            return render_template('register.html')
        
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            try:
                password_hash = hash_password(password)
                cursor.execute(
                    "INSERT INTO students (username, password_hash, full_name, learning_style) VALUES (%s, %s, %s, %s)",
                    (username, password_hash, full_name, learning_style)
                )
                conn.commit()
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('login'))
            except mysql.connector.IntegrityError:
                flash('Username already exists', 'error')
            except Exception as e:
                flash('Registration failed', 'error')
            finally:
                cursor.close()
                conn.close()
        else:
            flash('Database connection error', 'error')
    
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Get subjects
        cursor.execute("SELECT * FROM subjects")
        subjects = cursor.fetchall()
        
        # Get student progress
        cursor.execute("""
            SELECT COUNT(*) as topics_studied, 
                   AVG(proficiency_level) as avg_proficiency
            FROM student_progress 
            WHERE student_id = %s
        """, (session['user_id'],))
        progress = cursor.fetchone()
        
        # Get recent activity
        cursor.execute("""
            SELECT t.name as topic_name, s.name as subject_name, sp.last_studied, sp.proficiency_level
            FROM student_progress sp
            JOIN topics t ON sp.topic_id = t.id
            JOIN subjects s ON t.subject_id = s.id
            WHERE sp.student_id = %s
            ORDER BY sp.last_studied DESC
            LIMIT 5
        """, (session['user_id'],))
        recent_activity = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return render_template('dashboard.html', 
                             subjects=subjects,
                             progress=progress,
                             recent_activity=recent_activity,
                             user=session)
    
    return render_template('dashboard.html', subjects=[], progress={}, recent_activity=[], user=session)

@app.route('/subjects/<int:subject_id>')
def subject_topics(subject_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Get subject info
        cursor.execute("SELECT * FROM subjects WHERE id = %s", (subject_id,))
        subject = cursor.fetchone()
        
        # Get topics with progress
        cursor.execute("""
            SELECT t.*, 
                   COALESCE(sp.proficiency_level, 0) as proficiency,
                   COALESCE(sp.times_studied, 0) as times_studied
            FROM topics t
            LEFT JOIN student_progress sp ON t.id = sp.topic_id AND sp.student_id = %s
            WHERE t.subject_id = %s
            ORDER BY t.difficulty_level
        """, (session['user_id'], subject_id))
        
        topics = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return render_template('topics.html', subject=subject, topics=topics)
    
    flash('Database error', 'error')
    return redirect(url_for('dashboard'))

@app.route('/learn/<int:topic_id>')
def learn_topic(topic_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Get topic info
        cursor.execute("""
            SELECT t.*, s.name as subject_name 
            FROM topics t 
            JOIN subjects s ON t.subject_id = s.id 
            WHERE t.id = %s
        """, (topic_id,))
        topic = cursor.fetchone()
        
        if not topic:
            flash('Topic not found', 'error')
            return redirect(url_for('dashboard'))
        
        # Get student's learning style
        learning_style = session.get('learning_style', 'balanced')
        
        # Generate or retrieve AI lesson content using hybrid system
        lesson_content = generate_or_retrieve_lesson(topic_id, topic['name'], learning_style, topic['difficulty_level'])
        
        # Update student progress
        update_student_progress(session['user_id'], topic_id)
        
        cursor.close()
        conn.close()
        
        return render_template('learn.html', topic=topic, lesson=lesson_content)
    
    flash('Database error', 'error')
    return redirect(url_for('dashboard'))

@app.route('/test/<int:topic_id>')
def take_test(topic_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Get topic info
        cursor.execute("SELECT * FROM topics WHERE id = %s", (topic_id,))
        topic = cursor.fetchone()
        
        # Generate or retrieve questions using hybrid system
        questions = generate_or_retrieve_questions(topic_id, topic['name'])
        
        cursor.close()
        conn.close()
        
        return render_template('test.html', topic=topic, questions=questions)
    
    flash('Database error', 'error')
    return redirect(url_for('dashboard'))

@app.route('/api/submit_test', methods=['POST'])
def submit_test():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    topic_id = data.get('topic_id')
    answers = data.get('answers', {})
    
    # Calculate score and update progress
    score = calculate_test_score(topic_id, answers)
    update_proficiency(session['user_id'], topic_id, score)
    
    # Update learning style based on performance
    update_learning_style(session['user_id'], score)
    
    return jsonify({
        'score': score,
        'message': f'Test completed! Score: {score}%',
        'recommendation': get_recommendation(session['user_id'], topic_id, score)
    })

@app.route('/api/speech_to_text', methods=['POST'])
def speech_to_text():
    """Endpoint for voice-to-text functionality"""
    # This would integrate with a speech recognition service
    # For now, return a mock response
    return jsonify({
        'text': 'This is a mock speech-to-text response. In a real implementation, this would convert audio to text.',
        'confidence': 0.85
    })

@app.route('/api/text_to_speech', methods=['POST'])
def text_to_speech():
    """Endpoint for text-to-speech functionality"""
    data = request.get_json()
    text = data.get('text', '')
    
    # This would integrate with a TTS service
    # For now, return a mock response
    return jsonify({
        'audio_url': f'/static/audio/mock_tts_{hash(text)}.mp3',
        'success': True,
        'message': 'Text converted to speech successfully'
    })

@app.route('/api/update_learning_style', methods=['POST'])
def update_learning_style_api():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    learning_style = data.get('learning_style')
    
    if learning_style in ['visual', 'auditory', 'kinesthetic', 'reading_writing', 'balanced']:
        conn = get_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE students SET learning_style = %s WHERE id = %s",
                (learning_style, session['user_id'])
            )
            conn.commit()
            session['learning_style'] = learning_style
            cursor.close()
            conn.close()
            
            return jsonify({'success': True, 'message': 'Learning style updated'})
    
    return jsonify({'error': 'Invalid learning style'}), 400

@app.route('/api/set_ai_mode', methods=['POST'])
def set_ai_mode():
    """Set the AI generation mode (auto, online, offline)"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    mode = data.get('mode', 'auto')
    
    valid_modes = ['auto', 'online', 'offline']
    if mode in valid_modes:
        lesson_gen.set_mode(mode)
        return jsonify({'success': True, 'message': f'AI mode set to {mode}'})
    else:
        return jsonify({'error': f'Invalid mode. Use: {valid_modes}'}), 400

@app.route('/api/get_ai_mode', methods=['GET'])
def get_ai_mode():
    """Get the current AI generation mode"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    current_mode = lesson_gen.get_mode()
    return jsonify({'mode': current_mode})

@app.route('/api/clear_ai_cache', methods=['POST'])
def clear_ai_cache():
    """Clear the AI content cache"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    lesson_gen.clear_cache()
    return jsonify({'success': True, 'message': 'AI cache cleared'})

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM students WHERE id = %s", (session['user_id'],))
        user = cursor.fetchone()
        
        # Get learning statistics
        cursor.execute("""
            SELECT 
                COUNT(*) as total_topics_studied,
                AVG(proficiency_level) as overall_proficiency,
                MAX(last_studied) as last_active
            FROM student_progress 
            WHERE student_id = %s
        """, (session['user_id'],))
        stats = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        return render_template('profile.html', user=user, stats=stats)
    
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

# Helper Functions
def generate_or_retrieve_lesson(topic_id, topic_name, learning_style, difficulty):
    """Generate AI lesson or retrieve from database with personalization"""
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Check if lesson exists in database
        cursor.execute("SELECT * FROM ai_lessons WHERE topic_id = %s", (topic_id,))
        existing_lessons = cursor.fetchall()
        
        if existing_lessons:
            cursor.close()
            conn.close()
            lesson_content = organize_lesson_content(existing_lessons)
            return personalization_engine.personalize_content(lesson_content, learning_style, difficulty)
        
        # Generate new lesson content using hybrid AI system
        content_types = ['explanation', 'example', 'practice', 'summary']
        new_lessons = []
        
        for content_type in content_types:
            # Use the hybrid lesson generator
            content_text = lesson_gen.generate_lesson_content(topic_name, content_type, difficulty)
            
            # Store in database for future use
            cursor.execute("""
                INSERT INTO ai_lessons (topic_id, content_type, content_text, difficulty_level, ai_generated)
                VALUES (%s, %s, %s, %s, %s)
            """, (topic_id, content_type, content_text, difficulty, True))
            
            new_lessons.append({
                'content_type': content_type,
                'content_text': content_text
            })
        
        conn.commit()
        cursor.close()
        conn.close()
        
        lesson_content = organize_lesson_content(new_lessons)
        return personalization_engine.personalize_content(lesson_content, learning_style, difficulty)
    
    return []

def generate_or_retrieve_questions(topic_id, topic_name):
    """Generate AI questions or retrieve from database"""
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        # Check if questions exist in database
        cursor.execute("SELECT * FROM ai_questions WHERE topic_id = %s LIMIT 5", (topic_id,))
        existing_questions = cursor.fetchall()
        
        if existing_questions:
            cursor.close()
            conn.close()
            return existing_questions
        
        # Generate new questions using hybrid system
        new_questions = question_gen.generate_questions(topic_name, count=5)
        
        for q in new_questions:
            cursor.execute("""
                INSERT INTO ai_questions 
                (topic_id, question_text, option_a, option_b, option_c, option_d, correct_answer, explanation, difficulty_level, ai_generated)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (topic_id, q['question_text'], q['option_a'], q['option_b'], q['option_c'], q['option_d'], 
                  q['correct_answer'], q['explanation'], q.get('difficulty_level', 3), True))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return new_questions
    
    return []

def organize_lesson_content(lessons):
    """Organize lesson content by type"""
    organized = {
        'explanation': '',
        'examples': [],
        'practice': [],
        'summary': ''
    }
    
    for lesson in lessons:
        content_type = lesson['content_type']
        content_text = lesson['content_text']
        
        if content_type == 'explanation':
            organized['explanation'] = content_text
        elif content_type == 'example':
            organized['examples'].append(content_text)
        elif content_type == 'practice':
            organized['practice'].append(content_text)
        elif content_type == 'summary':
            organized['summary'] = content_text
    
    return organized

def update_student_progress(student_id, topic_id):
    """Update student progress when they study a topic"""
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO student_progress (student_id, topic_id, times_studied, last_studied)
            VALUES (%s, %s, 1, NOW())
            ON DUPLICATE KEY UPDATE 
            times_studied = times_studied + 1,
            last_studied = NOW()
        """, (student_id, topic_id))
        
        conn.commit()
        cursor.close()
        conn.close()

def calculate_test_score(topic_id, answers):
    """Calculate test score based on correct answers"""
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT id, correct_answer FROM ai_questions WHERE topic_id = %s", (topic_id,))
        questions = cursor.fetchall()
        
        correct = 0
        total = len(questions)
        
        for question in questions:
            q_id = str(question['id'])
            if answers.get(q_id) == question['correct_answer']:
                correct += 1
        
        cursor.close()
        conn.close()
        
        return int((correct / total) * 100) if total > 0 else 0
    
    return 0

def update_proficiency(student_id, topic_id, score):
    """Update student proficiency based on test score"""
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        
        # Convert score to proficiency (0-100 scale)
        proficiency = min(100, score)
        
        cursor.execute("""
            INSERT INTO student_progress (student_id, topic_id, proficiency_level)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE 
            proficiency_level = GREATEST(proficiency_level, %s)
        """, (student_id, topic_id, proficiency, proficiency))
        
        conn.commit()
        cursor.close()
        conn.close()

def update_learning_style(student_id, score):
    """Update learning style based on performance"""
    if score < 50:
        # If struggling, try a different learning style
        conn = get_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT learning_style FROM students WHERE id = %s", (student_id,))
            student = cursor.fetchone()
            
            if student:
                current_style = student['learning_style']
                styles = ['visual', 'auditory', 'kinesthetic', 'reading_writing', 'balanced']
                # Try a different style
                new_style = current_style
                while new_style == current_style and len(styles) > 1:
                    new_style = random.choice(styles)
                
                cursor.execute(
                    "UPDATE students SET learning_style = %s WHERE id = %s",
                    (new_style, student_id)
                )
                conn.commit()
                session['learning_style'] = new_style
            
            cursor.close()
            conn.close()

def get_recommendation(student_id, topic_id, score):
    """Get personalized recommendation based on test score"""
    if score >= 80:
        return "Great job! You've mastered this topic. Consider moving to more advanced topics."
    elif score >= 60:
        return "Good understanding! Some review would help solidify your knowledge."
    else:
        return "Let's review this topic again. Focus on the key concepts and try the practice exercises."

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    print("🤖 Starting SmartEduKit AI with Hybrid AI System...")
    print("Available AI Modes: auto, online, offline")
    print(f"Current AI Mode: {lesson_gen.get_mode()}")
    print("Access the application at: http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)