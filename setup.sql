-- Create a new database for AI version
CREATE DATABASE IF NOT EXISTS smartedukit_ai;
USE smartedukit_ai;

-- Students table
CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    grade_level INT DEFAULT 9,
    learning_style ENUM('visual', 'auditory', 'kinesthetic', 'reading_writing', 'balanced') DEFAULT 'balanced',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Subjects and topics (pre-defined structure)
CREATE TABLE subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    description TEXT,
    icon VARCHAR(50),
    difficulty ENUM('Beginner', 'Intermediate', 'Advanced') DEFAULT 'Beginner',
    topic_count INT DEFAULT 0,
    estimated_hours INT DEFAULT 10,
    completion_percentage INT DEFAULT 0
);

CREATE TABLE topics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    subject_id INT,
    name VARCHAR(100) NOT NULL,
    difficulty_level INT DEFAULT 1, -- 1-5 scale
    description TEXT,
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
);

-- Student progress tracking
CREATE TABLE student_progress (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    topic_id INT,
    proficiency_level INT DEFAULT 0, -- 0-100 scale
    last_studied TIMESTAMP,
    times_studied INT DEFAULT 0,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (topic_id) REFERENCES topics(id),
    UNIQUE KEY unique_student_topic (student_id, topic_id)
);

-- AI-generated lessons storage
CREATE TABLE ai_lessons (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT,
    content_type ENUM('explanation', 'example', 'practice', 'summary'),
    content_text TEXT NOT NULL,
    difficulty_level INT DEFAULT 3,
    tokens_used INT DEFAULT 0,
    ai_generated BOOLEAN DEFAULT FALSE,
    prompt_used TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (topic_id) REFERENCES topics(id)
);

-- AI-generated questions
CREATE TABLE ai_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT,
    question_text TEXT NOT NULL,
    option_a VARCHAR(255),
    option_b VARCHAR(255),
    option_c VARCHAR(255),
    option_d VARCHAR(255),
    correct_answer CHAR(1),
    explanation TEXT,
    difficulty_level INT DEFAULT 3,
    ai_generated BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (topic_id) REFERENCES topics(id)
);

-- Student interactions for personalization
CREATE TABLE student_interactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    topic_id INT,
    interaction_type ENUM('study', 'test', 'review'),
    time_spent INT DEFAULT 0, -- in seconds
    preferred_content_type ENUM('text', 'video', 'audio', 'interactive'),
    success_rate DECIMAL(5,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (topic_id) REFERENCES topics(id)
);

-- Insert predefined subjects and topics
INSERT INTO subjects (name, description, icon, difficulty, topic_count, estimated_hours) VALUES
('Mathematics', 'Learn numbers, algebra, geometry and more', 'calculator', 'Beginner', 6, 20),
('Physics', 'Understand the laws of the universe', 'lightning', 'Intermediate', 5, 25),
('Chemistry', 'Explore elements and reactions', 'flask', 'Intermediate', 5, 22);

-- Math topics
INSERT INTO topics (subject_id, name, difficulty_level, description) VALUES
(1, 'Algebra Basics', 1, 'Variables, expressions and equations'),
(1, 'Linear Equations', 2, 'Solving equations with one variable'),
(1, 'Quadratic Equations', 3, 'Equations with x² terms'),
(1, 'Geometry Fundamentals', 2, 'Shapes, angles and measurements'),
(1, 'Trigonometry', 4, 'Triangles and trigonometric functions'),
(1, 'Calculus Introduction', 5, 'Limits, derivatives and integrals');

-- Physics topics
INSERT INTO topics (subject_id, name, difficulty_level, description) VALUES
(2, 'Motion and Forces', 2, 'Newton''s laws and movement'),
(2, 'Energy and Work', 3, 'Different forms of energy'),
(2, 'Electricity', 4, 'Circuits and electrical concepts'),
(2, 'Waves and Sound', 3, 'Wave properties and sound waves'),
(2, 'Light and Optics', 4, 'Reflection, refraction and lenses');

-- Chemistry topics  
INSERT INTO topics (subject_id, name, difficulty_level, description) VALUES
(3, 'Atomic Structure', 2, 'Atoms, elements and periodic table'),
(3, 'Chemical Bonds', 3, 'How atoms connect together'),
(3, 'Chemical Reactions', 4, 'Reactants and products'),
(3, 'Acids and Bases', 3, 'pH scale and neutralization'),
(3, 'Organic Chemistry', 5, 'Carbon compounds and reactions');

-- Create a demo student account
INSERT INTO students (username, password_hash, full_name, learning_style) VALUES
('demo', '5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8', 'Demo Student', 'balanced');
-- Password: 'password'

-- Display success message
SELECT '✅ Database setup completed successfully!' AS '';
SELECT '📊 Tables created:' AS '';
SHOW TABLES;
SELECT '👤 Demo account: username="demo", password="password"' AS '';