// static/js/test.js

class TestManager {
    constructor() {
        this.answers = {};
        this.currentQuestion = 0;
        this.totalQuestions = 0;
        this.timeStarted = null;
    }
    
    initializeTest(questions) {
        this.questions = questions;
        this.totalQuestions = questions.length;
        this.timeStarted = new Date();
        this.renderQuestions();
        this.startTimer();
    }
    
    renderQuestions() {
        const container = document.getElementById('questions-container');
        if (!container) return;
        
        container.innerHTML = '';
        
        this.questions.forEach((question, index) => {
            const questionElement = this.createQuestionElement(question, index);
            container.appendChild(questionElement);
        });
        
        this.totalQuestions = this.questions.length;
        this.updateProgress();
    }
    
    createQuestionElement(question, index) {
        const questionDiv = document.createElement('div');
        questionDiv.className = 'test-question';
        questionDiv.innerHTML = `
            <h5>Question ${index + 1}</h5>
            <p class="mb-3">${question.question_text}</p>
            
            <div class="options">
                ${question.option_a ? this.createOption('A', question.option_a, question.id) : ''}
                ${question.option_b ? this.createOption('B', question.option_b, question.id) : ''}
                ${question.option_c ? this.createOption('C', question.option_c, question.id) : ''}
                ${question.option_d ? this.createOption('D', question.option_d, question.id) : ''}
            </div>
            
            ${question.explanation ? `
                <div class="explanation mt-3 d-none" id="explanation-${question.id}">
                    <div class="alert alert-info">
                        <strong>Explanation:</strong> ${question.explanation}
                    </div>
                </div>
            ` : ''}
        `;
        
        return questionDiv;
    }
    
    createOption(letter, text, questionId) {
        return `
            <label class="option-label">
                <input type="radio" name="question-${questionId}" value="${letter}" 
                       onchange="testManager.selectAnswer(${questionId}, '${letter}')">
                <strong>${letter}.</strong> ${text}
            </label>
        `;
    }
    
    selectAnswer(questionId, answer) {
        this.answers[questionId] = answer;
        
        // Update UI
        const labels = document.querySelectorAll(`input[name="question-${questionId}"]`).parentElement;
        labels.forEach(label => label.classList.remove('selected'));
        
        const selectedLabel = document.querySelector(`input[name="question-${questionId}"][value="${answer}"]`).parentElement;
        selectedLabel.classList.add('selected');
        
        this.updateProgress();
    }
    
    updateProgress() {
        const answered = Object.keys(this.answers).length;
        const progress = (answered / this.totalQuestions) * 100;
        
        // Update progress bar
        const progressBar = document.getElementById('test-progress');
        if (progressBar) {
            progressBar.style.width = `${progress}%`;
            progressBar.textContent = `${answered}/${this.totalQuestions}`;
        }
        
        // Update submit button
        const submitBtn = document.getElementById('submit-test');
        if (submitBtn) {
            submitBtn.disabled = answered < this.totalQuestions;
            submitBtn.textContent = answered < this.totalQuestions ? 
                `Submit Test (${answered}/${this.totalQuestions})` : 
                'Submit Test';
        }
    }
    
    startTimer() {
        this.timerInterval = setInterval(() => {
            const now = new Date();
            const elapsed = Math.floor((now - this.timeStarted) / 1000);
            const minutes = Math.floor(elapsed / 60);
            const seconds = elapsed % 60;
            
            const timerElement = document.getElementById('test-timer');
            if (timerElement) {
                timerElement.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
            }
        }, 1000);
    }
    
    async submitTest() {
        const submitBtn = document.getElementById('submit-test');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="loading-spinner"></span> Submitting...';
        }
        
        try {
            const response = await fetch('/api/submit_test', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    topic_id: window.currentTopicId,
                    answers: this.answers
                })
            });
            
            const result = await response.json();
            
            if (response.ok) {
                this.showResults(result);
            } else {
                throw new Error(result.error || 'Submission failed');
            }
            
        } catch (error) {
            console.error('Test submission error:', error);
            alert('Error submitting test: ' + error.message);
            
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.textContent = 'Submit Test';
            }
        }
    }
    
    showResults(result) {
        clearInterval(this.timerInterval);
        
        // Calculate score details
        const correctAnswers = Object.keys(this.answers).filter(qId => {
            const question = this.questions.find(q => q.id == qId);
            return question && this.answers[qId] === question.correct_answer;
        }).length;
        
        const resultsHTML = `
            <div class="card success-pulse">
                <div class="card-body text-center">
                    <h2 class="text-${result.score >= 70 ? 'success' : result.score >= 50 ? 'warning' : 'danger'}">
                        ${result.score}%
                    </h2>
                    <h4>Test Completed!</h4>
                    <p class="text-muted">${correctAnswers} out of ${this.totalQuestions} questions correct</p>
                    <p>${result.message}</p>
                    
                    <div class="mt-4">
                        <button class="btn btn-primary me-2" onclick="location.reload()">
                            <i class="bi bi-arrow-repeat"></i> Try Again
                        </button>
                        <button class="btn btn-success" onclick="window.location.href='/learn/${window.currentTopicId}'">
                            <i class="bi bi-book"></i> Review Topic
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        const container = document.getElementById('test-container');
        if (container) {
            container.innerHTML = resultsHTML;
        }
    }
    
    showExplanation(questionId) {
        const explanation = document.getElementById(`explanation-${questionId}`);
        if (explanation) {
            explanation.classList.toggle('d-none');
        }
    }
}

// Global test manager instance
const testManager = new TestManager();

// Initialize test when page loads
document.addEventListener('DOMContentLoaded', function() {
    if (typeof window.testQuestions !== 'undefined') {
        testManager.initializeTest(window.testQuestions);
    }
});

// Make functions globally available
window.testManager = testManager;