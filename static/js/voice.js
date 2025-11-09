// static/js/voice.js

class VoiceAssistant {
    constructor() {
        this.isListening = false;
        this.recognition = null;
        this.synthesis = null;
        this.isSpeaking = false;
        
        this.initializeVoiceFeatures();
    }
    
    initializeVoiceFeatures() {
        // Check browser support
        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
            console.warn('Speech recognition not supported in this browser');
            return;
        }
        
        // Initialize speech recognition
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        this.recognition = new SpeechRecognition();
        
        this.recognition.continuous = false;
        this.recognition.interimResults = false;
        this.recognition.lang = 'en-US';
        
        this.recognition.onstart = () => {
            this.isListening = true;
            this.updateUI();
        };
        
        this.recognition.onend = () => {
            this.isListening = false;
            this.updateUI();
        };
        
        this.recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            this.handleVoiceCommand(transcript);
        };
        
        this.recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            this.isListening = false;
            this.updateUI();
            this.showMessage('Voice recognition error: ' + event.error, 'error');
        };
        
        // Initialize speech synthesis
        if ('speechSynthesis' in window) {
            this.synthesis = window.speechSynthesis;
        }
    }
    
    startListening() {
        if (!this.recognition) {
            this.showMessage('Voice recognition not supported in your browser', 'error');
            return;
        }
        
        try {
            this.recognition.start();
        } catch (error) {
            console.error('Error starting speech recognition:', error);
        }
    }
    
    stopListening() {
        if (this.recognition && this.isListening) {
            this.recognition.stop();
        }
    }
    
    handleVoiceCommand(transcript) {
        const command = transcript.toLowerCase().trim();
        this.showMessage(`You said: "${command}"`, 'info');
        
        // Process voice commands
        if (command.includes('read') || command.includes('speak')) {
            this.readCurrentContent();
        } else if (command.includes('next') || command.includes('continue')) {
            this.navigateToNextSection();
        } else if (command.includes('previous') || command.includes('back')) {
            this.navigateToPreviousSection();
        } else if (command.includes('explain') || command.includes('what is')) {
            this.explainCurrentConcept();
        } else if (command.includes('test') || command.includes('quiz')) {
            this.startTest();
        } else if (command.includes('stop speaking') || command.includes('be quiet')) {
            this.stopSpeaking();
        } else {
            this.showMessage('Voice command received. Say "read" to hear the content, "next" for next section, or "explain" for more details.', 'info');
        }
    }
    
    readCurrentContent() {
        // Get the main content from the page
        const contentElements = document.querySelectorAll('.lesson-content, .card-body p, .explanation');
        let content = '';
        
        contentElements.forEach(element => {
            if (element.offsetParent !== null) { // Only visible elements
                content += element.textContent + '. ';
            }
        });
        
        if (content.trim()) {
            this.speakText(content.substring(0, 2000)); // Limit length
        } else {
            this.speakText("No content available to read.");
        }
    }
    
    speakText(text, rate = 0.9) {
        if (!this.synthesis) {
            this.showMessage('Text-to-speech not supported in your browser', 'error');
            return;
        }
        
        // Stop any ongoing speech
        this.stopSpeaking();
        
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = rate;
        utterance.pitch = 1;
        utterance.volume = 0.8;
        utterance.lang = 'en-US';
        
        utterance.onstart = () => {
            this.isSpeaking = true;
            this.updateUI();
        };
        
        utterance.onend = () => {
            this.isSpeaking = false;
            this.updateUI();
        };
        
        utterance.onerror = (event) => {
            console.error('Speech synthesis error:', event);
            this.isSpeaking = false;
            this.updateUI();
            this.showMessage('Error speaking text', 'error');
        };
        
        this.synthesis.speak(utterance);
    }
    
    stopSpeaking() {
        if (this.synthesis && this.isSpeaking) {
            this.synthesis.cancel();
            this.isSpeaking = false;
            this.updateUI();
        }
    }
    
    navigateToNextSection() {
        const sections = document.querySelectorAll('section, .card');
        let currentSection = null;
        
        // Find current visible section
        for (let section of sections) {
            const rect = section.getBoundingClientRect();
            if (rect.top >= 0 && rect.top < window.innerHeight / 2) {
                currentSection = section;
                break;
            }
        }
        
        // Navigate to next section
        if (currentSection && currentSection.nextElementSibling) {
            currentSection.nextElementSibling.scrollIntoView({ behavior: 'smooth' });
            this.speakText("Moving to next section");
        } else {
            this.speakText("This is the last section");
        }
    }
    
    navigateToPreviousSection() {
        const sections = document.querySelectorAll('section, .card');
        let currentSection = null;
        
        // Find current visible section
        for (let section of sections) {
            const rect = section.getBoundingClientRect();
            if (rect.top >= 0 && rect.top < window.innerHeight / 2) {
                currentSection = section;
                break;
            }
        }
        
        // Navigate to previous section
        if (currentSection && currentSection.previousElementSibling) {
            currentSection.previousElementSibling.scrollIntoView({ behavior: 'smooth' });
            this.speakText("Moving to previous section");
        } else {
            this.speakText("This is the first section");
        }
    }
    
    explainCurrentConcept() {
        const currentHeading = document.querySelector('h1, h2, h3, h4, h5, h6');
        if (currentHeading) {
            const concept = currentHeading.textContent;
            this.speakText(`Let me explain ${concept}. This is an important concept that requires understanding of fundamental principles. Would you like me to read the detailed explanation?`);
        } else {
            this.speakText("I'm not sure what concept you want explained. Please navigate to a specific section.");
        }
    }
    
    startTest() {
        const testButton = document.querySelector('a[href*="test"], button:contains("Test")');
        if (testButton) {
            testButton.click();
            this.speakText("Starting test. Good luck!");
        } else {
            this.speakText("No test available for this topic yet.");
        }
    }
    
    updateUI() {
        const listenBtn = document.getElementById('voice-listen-btn');
        const speakBtn = document.getElementById('voice-speak-btn');
        const status = document.getElementById('voice-status');
        
        if (listenBtn) {
            if (this.isListening) {
                listenBtn.classList.add('listening');
                listenBtn.innerHTML = '<i class="bi bi-mic-fill"></i>';
            } else {
                listenBtn.classList.remove('listening');
                listenBtn.innerHTML = '<i class="bi bi-mic"></i>';
            }
        }
        
        if (speakBtn) {
            if (this.isSpeaking) {
                speakBtn.classList.add('speaking');
                speakBtn.innerHTML = '<i class="bi bi-volume-up-fill"></i>';
            } else {
                speakBtn.classList.remove('speaking');
                speakBtn.innerHTML = '<i class="bi bi-volume-up"></i>';
            }
        }
        
        if (status) {
            if (this.isListening) {
                status.textContent = 'Listening...';
                status.className = 'text-warning';
            } else if (this.isSpeaking) {
                status.textContent = 'Speaking...';
                status.className = 'text-info';
            } else {
                status.textContent = 'Voice assistant ready';
                status.className = 'text-muted';
            }
        }
    }
    
    showMessage(message, type = 'info') {
        // Create toast notification
        const toast = document.createElement('div');
        toast.className = `toast align-items-center text-bg-${type} border-0`;
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;
        
        const container = document.getElementById('toast-container') || this.createToastContainer();
        container.appendChild(toast);
        
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
        
        toast.addEventListener('hidden.bs.toast', () => {
            toast.remove();
        });
    }
    
    createToastContainer() {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
        return container;
    }
    
    // API integration for advanced features
    async convertTextToSpeech(text) {
        try {
            const response = await fetch('/api/text_to_speech', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text })
            });
            
            const result = await response.json();
            if (result.success) {
                // Play the generated audio
                const audio = new Audio(result.audio_url);
                audio.play();
            }
        } catch (error) {
            console.error('TTS API error:', error);
            // Fallback to browser TTS
            this.speakText(text);
        }
    }
    
    async convertSpeechToText(audioBlob) {
        try {
            const formData = new FormData();
            formData.append('audio', audioBlob);
            
            const response = await fetch('/api/speech_to_text', {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            return result.text;
        } catch (error) {
            console.error('STT API error:', error);
            return null;
        }
    }
}

// Initialize voice assistant when page loads
document.addEventListener('DOMContentLoaded', function() {
    window.voiceAssistant = new VoiceAssistant();
    
    // Add voice controls to the page if they don't exist
    if (!document.getElementById('voice-controls')) {
        const voiceControls = document.createElement('div');
        voiceControls.id = 'voice-controls';
        voiceControls.className = 'voice-controls position-fixed bottom-0 end-0 m-3';
        voiceControls.innerHTML = `
            <div class="card">
                <div class="card-body text-center">
                    <h6 class="card-title"><i class="bi bi-robot"></i> Voice Assistant</h6>
                    <div class="btn-group" role="group">
                        <button id="voice-listen-btn" class="btn btn-outline-primary voice-btn" 
                                onclick="window.voiceAssistant.startListening()">
                            <i class="bi bi-mic"></i>
                        </button>
                        <button id="voice-speak-btn" class="btn btn-outline-info voice-btn" 
                                onclick="window.voiceAssistant.readCurrentContent()">
                            <i class="bi bi-volume-up"></i>
                        </button>
                        <button class="btn btn-outline-danger voice-btn" 
                                onclick="window.voiceAssistant.stopSpeaking()">
                            <i class="bi bi-stop-circle"></i>
                        </button>
                    </div>
                    <div id="voice-status" class="mt-2 small text-muted">Voice assistant ready</div>
                </div>
            </div>
        `;
        document.body.appendChild(voiceControls);
    }
});

// Make voice assistant globally available
window.VoiceAssistant = VoiceAssistant;