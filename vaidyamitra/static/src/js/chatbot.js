// Chatbot functionality for Vaidyamitra
document.addEventListener('DOMContentLoaded', function() {
    // DOM Elements
    const chatMessages = document.getElementById('chat-messages');
    const userInput = document.getElementById('user-input');
    const userInputHi = document.getElementById('user-input-hi');
    const sendBtn = document.getElementById('send-btn');
    const voiceBtn = document.getElementById('voice-btn');
    const ttsToggle = document.getElementById('tts-toggle');
    const chatbotContainer = document.getElementById('chatbot-container');
    const chatbotToggle = document.getElementById('chatbot-toggle');
    const minimizeChat = document.getElementById('minimize-chat');
    const closeChat = document.getElementById('close-chat');

    // State
    let isListening = false;
    let recognition;
    let isMinimized = false;

    // Initialize speech recognition if available
    function initSpeechRecognition() {
        try {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {
                console.warn('Speech recognition not supported in this browser');
                voiceBtn.style.display = 'none';
                return;
            }

            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;

            recognition.onstart = () => {
                isListening = true;
                voiceBtn.innerHTML = '<i class="fas fa-microphone-slash"></i>';
                voiceBtn.classList.add('listening');
            };

            recognition.onend = () => {
                isListening = false;
                voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
                voiceBtn.classList.remove('listening');
            };

            recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                const activeInput = document.body.getAttribute('data-lang') === 'hi' ? userInputHi : userInput;
                activeInput.value = transcript;
                sendMessage();
            };

            recognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                addBotMessage(
                    document.body.getAttribute('data-lang') === 'hi' ?
                    'मैं आपकी आवाज़ नहीं समझ पाया। कृपया टाइप करके पूछें।' :
                    "I couldn't understand your voice. Please type your query.",
                    'error'
                );
            };

        } catch (e) {
            console.error('Error initializing speech recognition:', e);
            voiceBtn.style.display = 'none';
        }
    }

    // Initialize the chatbot
    function initChatbot() {
        // Add welcome message after a short delay
        setTimeout(() => {
            addBotMessage(
                document.body.getAttribute('data-lang') === 'hi' ?
                'नमस्ते! मैं वैद्यमित्र हूं, आपकी एआई स्वास्थ्य सहायिका। मैं आपकी कैसे मदद कर सकती हूं?' :
                'Hello! I\'m Vaidyamitra, your AI health assistant. How can I help you today?'
            );
        }, 500);

        // Initialize speech recognition
        initSpeechRecognition();

        // Load chat history if available
        loadChatHistory();
    }

    // Toggle voice recognition
    function toggleVoiceRecognition() {
        if (!recognition) return;

        if (isListening) {
            recognition.stop();
        } else {
            const lang = document.body.getAttribute('data-lang') || 'en';
            recognition.lang = lang === 'hi' ? 'hi-IN' : 'en-IN';
            recognition.start();
        }
    }

    // Send message function
    async function sendMessage() {
        const lang = document.body.getAttribute('data-lang') || 'en';
        const message = (lang === 'hi' ? userInputHi.value : userInput.value).trim();

        if (!message) return;

        // Add user message to chat
        addUserMessage(message);

        // Clear input
        userInput.value = '';
        userInputHi.value = '';

        // Show typing indicator
        showTypingIndicator();

        try {
            // Get response from the server
            const response = await fetch('/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify({ message, lang })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();

            // Remove typing indicator
            removeTypingIndicator();

            if (data && data.response) {
                // Add bot response
                addBotMessage(data.response);

                // Speak the response if TTS is enabled
                if (ttsToggle && ttsToggle.checked) {
                    speakMessage(data.response);
                }
            } else {
                // Fallback to local response if API fails
                const localResp = getLocalResponse(message);
                addBotMessage(localResp);
            }

        } catch (error) {
            console.error('Error sending message:', error);
            removeTypingIndicator();
            addBotMessage(
                lang === 'hi' ?
                'माफ़ कीजिए, कोई त्रुटि हुई। कृपया बाद में पुनः प्रयास करें।' :
                'Sorry, an error occurred. Please try again later.',
                'error'
            );
        }
    }

    // Show typing indicator
    function showTypingIndicator() {
        const typingHtml = `
            <div class="message bot-message" id="typing-indicator">
                <div class="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;
        chatMessages.insertAdjacentHTML('beforeend', typingHtml);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Remove typing indicator
    function removeTypingIndicator() {
        const indicator = document.getElementById('typing-indicator');
        if (indicator) {
            indicator.remove();
        }
    }

    // Add user message to chat
    function addUserMessage(message) {
        const timeString = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const messageHtml = `
            <div class="message user-message" data-time="${timeString}">
                <div class="message-content">
                    <div class="message-text">${escapeHtml(message)}</div>
                    <div class="message-time">${timeString}</div>
                </div>
            </div>
        `;
        chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        // Save to chat history
        saveChatToHistory('user', message, timeString);
    }

    // Add bot message to chat
    function addBotMessage(message, type = 'normal') {
        const timeString = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const messageClass = type === 'error' ? 'error-message' : 'bot-message';

        const messageHtml = `
            <div class="message ${messageClass}" data-time="${timeString}">
                <div class="message-content">
                    <div class="message-text">${formatMessage(message)}</div>
                    <div class="message-time">${timeString}</div>
                </div>
            </div>
        `;

        // Remove typing indicator if present
        removeTypingIndicator();

        // Add message
        chatMessages.insertAdjacentHTML('beforeend', messageHtml);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        // Save to chat history if not an error
        if (type !== 'error') {
            saveChatToHistory('bot', message, timeString);
        }
    }

    // Format message with proper line breaks and clickable links
    function formatMessage(message) {
        return escapeHtml(message)
            .replace(/\n/g, '<br>')
            .replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>');
    }

    // Escape HTML to prevent XSS
    function escapeHtml(unsafe) {
        if (!unsafe) return '';
        return unsafe
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    // Speak message using speech synthesis
    function speakMessage(message) {
        if (!('speechSynthesis' in window)) return;

        window.speechSynthesis.cancel(); // cancel ongoing speech
        const utterance = new SpeechSynthesisUtterance(message);

        const lang = document.body.getAttribute('data-lang') || 'en';
        utterance.lang = lang === 'hi' ? 'hi-IN' : 'en-IN';

        const voices = window.speechSynthesis.getVoices();
        const indianVoice = voices.find(voice =>
            voice.lang.includes('IN') || voice.name.includes('India'));
        if (indianVoice) utterance.voice = indianVoice;

        utterance.rate = 0.9;
        utterance.pitch = 1.1;

        window.speechSynthesis.speak(utterance);
    }

    // Local fallback responses
    function getLocalResponse(message) {
        const lang = document.body.getAttribute('data-lang') || 'en';
        const lowerMessage = message.toLowerCase();

        const responses = {
            'fever': {
                en: "For fever:\n1. Rest and drink fluids\n2. Take paracetamol\n3. Use a cool compress\n4. Monitor temperature",
                hi: "बुखार के लिए:\n1. आराम करें और तरल पदार्थ पिएं\n2. पैरासिटामोल लें\n3. ठंडा सेक करें\n4. तापमान की निगरानी करें"
            },
            'hi': {
                en: "Hello! How can I assist you with your health today?",
                hi: "नमस्ते! मैं आपकी सेहत के बारे में कैसे मदद कर सकता हूं?"
            },
            'thank': {
                en: "You're welcome! Feel free to ask more questions.",
                hi: "आपका स्वागत है! और प्रश्न बेझिझक पूछें।"
            }
        };

        for (const [key, response] of Object.entries(responses)) {
            if (lowerMessage.includes(key)) {
                return response[lang] || response['en'];
            }
        }

        return lang === 'hi'
            ? 'क्षमा करें, मैं आपके प्रश्न का उत्तर नहीं दे सकता।'
            : "I'm sorry, I couldn't understand your query.";
    }

    // Save chat to local storage
    function saveChatToHistory(role, content, timestamp) {
        try {
            const chatHistory = JSON.parse(localStorage.getItem('vaidyamitra_chat_history') || '[]');
            chatHistory.push({ role, content, timestamp });
            if (chatHistory.length > 100) chatHistory.splice(0, chatHistory.length - 100);
            localStorage.setItem('vaidyamitra_chat_history', JSON.stringify(chatHistory));
        } catch (e) {
            console.error('Error saving chat history:', e);
        }
    }

    // Load chat history
    function loadChatHistory() {
        try {
            const chatHistory = JSON.parse(localStorage.getItem('vaidyamitra_chat_history') || '[]');
            chatHistory.forEach(msg => {
                if (msg.role === 'user') addUserMessage(msg.content);
                else if (msg.role === 'bot') addBotMessage(msg.content);
            });
        } catch (e) {
            console.error('Error loading chat history:', e);
        }
    }

    // Clear chat history
    function clearChatHistory() {
        if (confirm(document.body.getAttribute('data-lang') === 'hi'
            ? 'क्या आप चैट इतिहास साफ़ करना चाहते हैं?'
            : 'Are you sure you want to clear chat history?')) {
            localStorage.removeItem('vaidyamitra_chat_history');
            location.reload();
        }
    }

    // Event Listeners
    sendBtn.addEventListener('click', sendMessage);

    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    userInputHi.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    voiceBtn.addEventListener('click', toggleVoiceRecognition);

    // Toggle chat window
    chatbotToggle.addEventListener('click', () => {
        chatbotContainer.classList.toggle('visible');
        isMinimized = !chatbotContainer.classList.contains('visible');

        if (!isMinimized) {
            setTimeout(() => {
                const activeInput = document.body.getAttribute('data-lang') === 'hi' ? userInputHi : userInput;
                activeInput.focus();
            }, 300);
        }
    });

    // Minimize chat
    minimizeChat.addEventListener('click', (e) => {
        e.stopPropagation();
        chatbotContainer.classList.remove('visible');
        isMinimized = true;
    });

    // Close chat
    closeChat.addEventListener('click', (e) => {
        e.stopPropagation();
        chatbotContainer.classList.remove('visible');
        isMinimized = true;
    });

    // Initialize chatbot
    initChatbot();

    // Load voices when available
    if ('speechSynthesis' in window) {
        speechSynthesis.onvoiceschanged = function() {
            // Voices loaded
        };
    }
});
