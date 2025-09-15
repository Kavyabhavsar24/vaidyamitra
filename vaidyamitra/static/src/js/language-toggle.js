document.addEventListener('DOMContentLoaded', function() {
    const langEnBtn = document.getElementById('lang-en');
    const langHiBtn = document.getElementById('lang-hi');
    
    // Check for saved language preference or default to English
    const savedLang = localStorage.getItem('vaidyamitra-lang') || 'en';
    setLanguage(savedLang);
    
    // Set button active state based on current language
    if (savedLang === 'hi') {
        langHiBtn.classList.add('active');
        langEnBtn.classList.remove('active');
    } else {
        langEnBtn.classList.add('active');
        langHiBtn.classList.remove('active');
    }
    
    // English button click handler
    langEnBtn.addEventListener('click', function() {
        setLanguage('en');
        localStorage.setItem('vaidyamitra-lang', 'en');
        langEnBtn.classList.add('active');
        langHiBtn.classList.remove('active');
        
        // Update chatbot placeholder
        document.getElementById('user-input').style.display = 'block';
        document.getElementById('user-input-hi').style.display = 'none';
    });
    
    // Hindi button click handler
    langHiBtn.addEventListener('click', function() {
        setLanguage('hi');
        localStorage.setItem('vaidyamitra-lang', 'hi');
        langHiBtn.classList.add('active');
        langEnBtn.classList.remove('active');
        
        // Update chatbot placeholder
        document.getElementById('user-input').style.display = 'none';
        document.getElementById('user-input-hi').style.display = 'block';
    });
    
    // Function to set language across the application
    function setLanguage(lang) {
        document.body.setAttribute('data-lang', lang);
        
        // Update any dynamic text that isn't handled by CSS
        updateDynamicText(lang);
    }
    
    // Function to update any JavaScript-generated text
    function updateDynamicText(lang) {
        // Update elements that aren't handled by the CSS show/hide
        const elementsToTranslate = [
            { id: 'chatbot-title', en: 'Vaidya Mitra Chatbot', hi: 'वैद्य मित्र चैटबॉट' },
            { id: 'chatbot-placeholder', en: 'Type your health query...', hi: 'अपना स्वास्थ्य प्रश्न लिखें...' },
            { id: 'tts-label', en: 'Voice Response:', hi: 'आवाज़ जवाब:' }
        ];
        
        elementsToTranslate.forEach(item => {
            const element = document.getElementById(item.id);
            if (element) {
                element.textContent = lang === 'hi' ? item.hi : item.en;
            }
        });
    }
    
    // Initialize placeholders based on current language
    const currentLang = document.body.getAttribute('data-lang') || 'en';
    if (currentLang === 'hi') {
        document.getElementById('user-input').style.display = 'none';
        document.getElementById('user-input-hi').style.display = 'block';
    } else {
        document.getElementById('user-input').style.display = 'block';
        document.getElementById('user-input-hi').style.display = 'none';
    }
});