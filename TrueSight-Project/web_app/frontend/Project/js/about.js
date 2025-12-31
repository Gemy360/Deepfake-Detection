// ==========================================
// GLOBAL STATE
// ==========================================
let currentPage = 'landing';
let uploadStatus = 'idle'; // 'idle', 'analyzing', 'result'
let isChatOpen = false;
let chatHistory = [
    {
        role: 'model',
        text: 'System Online. I am the TrueSight Neural Interface. Ask me about our CNN-Transformer architecture or Deepfake detection methodologies.'
    }
];
let isChatThinking = false;
let awaitingApiKey = false; // New state for key entry

// Gemini API Key - Configured by User
let GEMINI_API_KEY = 'AIzaSyCoFEwT5kFYVC3j3JtpKxf-PqqHx-eaCZM';

// ==========================================
// NAVIGATION FUNCTIONS - UPDATED
// ==========================================
function navigateToPage(page) {
    currentPage = page;

    if (page === 'landing') {
        // إذا كنا في صفحة about، نروح لصفحة index
        if (window.location.pathname.includes('about.html')) {
            window.location.href = 'index.html';
        }
    } else if (page === 'details') {
        // نروح لصفحة about
        window.location.href = 'about.html';
    }

    // Close mobile menu
    closeMobileMenu();
}

function updateNavLinks() {
    const navLinks = document.querySelectorAll('.nav-link');
    const currentPath = window.location.pathname;

    navLinks.forEach(link => {
        const page = link.getAttribute('data-page');

        // تحديد الصفحة النشطة بناءً على الـ URL
        if (page === 'landing' && (currentPath.includes('index.html') || currentPath.endsWith('/'))) {
            link.classList.add('active');
        } else if (page === 'details' && currentPath.includes('about.html')) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

function toggleMobileMenu() {
    const mobileMenu = document.getElementById('mobileMenu');
    const menuIcon = document.querySelector('.menu-icon');
    const closeIcon = document.querySelector('.close-icon');

    if (mobileMenu.classList.contains('hidden')) {
        mobileMenu.classList.remove('hidden');
        menuIcon.classList.add('hidden');
        closeIcon.classList.remove('hidden');
    } else {
        closeMobileMenu();
    }
}

function closeMobileMenu() {
    const mobileMenu = document.getElementById('mobileMenu');
    const menuIcon = document.querySelector('.menu-icon');
    const closeIcon = document.querySelector('.close-icon');

    mobileMenu.classList.add('hidden');
    menuIcon.classList.remove('hidden');
    closeIcon.classList.add('hidden');
}

// ==========================================
// SCROLL FUNCTIONS
// ==========================================
function scrollToUpload() {
    // إذا كنا في about page، نروح أول لـ index ثم نعمل scroll
    if (window.location.pathname.includes('about.html')) {
        window.location.href = 'index.html#uploadSection';
    } else {
        const uploadSection = document.getElementById('uploadSection');
        uploadSection.scrollIntoView({ behavior: 'smooth' });
    }
}

// Handle navbar scroll effect
window.addEventListener('scroll', function () {
    const navbar = document.getElementById('navbar');
    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
    } else {
        navbar.classList.remove('scrolled');
    }
});

// ==========================================
// UPLOAD FUNCTIONS
// ==========================================
function handleFakeUpload() {
    uploadStatus = 'analyzing';
    updateUploadUI();

    setTimeout(() => {
        uploadStatus = 'result';
        updateUploadUI();
    }, 3000);
}

function updateUploadUI() {
    const idleState = document.getElementById('uploadIdle');
    const analyzingState = document.getElementById('uploadAnalyzing');
    const resultState = document.getElementById('uploadResult');

    if (!idleState || !analyzingState || !resultState) return;

    idleState.classList.add('hidden');
    analyzingState.classList.add('hidden');
    resultState.classList.add('hidden');

    if (uploadStatus === 'idle') {
        idleState.classList.remove('hidden');
    } else if (uploadStatus === 'analyzing') {
        analyzingState.classList.remove('hidden');
    } else if (uploadStatus === 'result') {
        resultState.classList.remove('hidden');
    }
}

function resetUpload() {
    uploadStatus = 'idle';
    updateUploadUI();

    const aiReportContent = document.getElementById('aiReportContent');
    const generateBtn = document.getElementById('generateReportBtn');

    if (aiReportContent && generateBtn) {
        aiReportContent.classList.add('hidden');
        generateBtn.classList.remove('hidden');
        generateBtn.disabled = false;
        generateBtn.innerHTML = `
            <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
            </svg>
            Generate Forensic Summary
        `;
    }
}

// ==========================================
// INITIALIZATION
// ==========================================
document.addEventListener('DOMContentLoaded', function () {
    // Initialize nav links
    updateNavLinks();

    // Initialize upload UI (only if elements exist)
    updateUploadUI();

    // Handle hash navigation (for #uploadSection)
    if (window.location.hash === '#uploadSection') {
        setTimeout(() => {
            const uploadSection = document.getElementById('uploadSection');
            if (uploadSection) {
                uploadSection.scrollIntoView({ behavior: 'smooth' });
            }
        }, 100);
    }

    console.log('TrueSight App Initialized');
});

// الباقي من الكود كما هو...
// (الـ Gemini API functions و Chat functions و Utility functions)





// ==========================================
// GEMINI AI FUNCTIONS
// ==========================================
// ==========================================
// GEMINI AI FUNCTIONS
// ==========================================
async function callGeminiAPI(prompt, systemInstruction = '') {
    // Check key
    if (!GEMINI_API_KEY) {
        return "MISSING_KEY";
    }

    try {
        const response = await fetch(
            `https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=${GEMINI_API_KEY}`,
            {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    contents: [{ parts: [{ text: prompt }] }],
                    systemInstruction: { parts: [{ text: systemInstruction }] }
                })
            }
        );

        if (!response.ok) {
            throw new Error('API Call Failed');
        }

        const data = await response.json();
        return data.candidates?.[0]?.content?.parts?.[0]?.text ||
            "System Error: Could not retrieve neural data.";
    } catch (error) {
        console.error('Gemini API Error:', error);
        return "Connection Error: Neural link unstable. Please try again.";
    }
}

// Generate Forensic Report
async function generateForensicReport() {
    const generateBtn = document.getElementById('generateReportBtn');
    const aiReportContent = document.getElementById('aiReportContent');
    const reportText = aiReportContent.querySelector('.ai-report-text');

    // Disable button and show loading
    generateBtn.disabled = true;
    generateBtn.innerHTML = `
        <svg class="btn-icon loading" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2v4m0 12v4M4.93 4.93l2.83 2.83m8.48 8.48l2.83 2.83M2 12h4m12 0h4M4.93 19.07l2.83-2.83m8.48-8.48l2.83-2.83"></path>
        </svg>
        Generating Analysis...
    `;

    const systemPrompt = "You are the TrueSight AI Forensic Engine. Your goal is to generate a highly technical, professional digital forensics summary based on detected deepfake anomalies. Use academic and technical jargon (e.g., 'temporal inconsistencies', 'GAN artifacts', 'frame-level analysis', 'lighting vectors'). Keep it concise (under 80 words) and authoritative.";

    const userPrompt = "Generate a forensic summary for a video ID #TS-9928-XJ. Detected anomalies: 1. Inconsistent lighting vectors on facial landmarks (frames 145-210). 2. Lip synchronization latency > 45ms. Conclude that the video is likely manipulated.";

    const text = await callGeminiAPI(userPrompt, systemPrompt);

    // Hide button and show report
    generateBtn.classList.add('hidden');
    aiReportContent.classList.remove('hidden');
    reportText.textContent = text;
}

// ==========================================
// CHAT FUNCTIONS
// ==========================================
function toggleChat() {
    isChatOpen = !isChatOpen;

    const chatButton = document.getElementById('chatButton');
    const chatWindow = document.getElementById('chatWindow');

    if (isChatOpen) {
        chatButton.classList.add('hidden');
        chatWindow.classList.remove('hidden');

        // Render initial message if first time
        if (chatHistory.length === 1) {
            renderChatMessages();
        }
    } else {
        chatButton.classList.remove('hidden');
        chatWindow.classList.add('hidden');
    }
}

function renderChatMessages() {
    const chatMessages = document.getElementById('chatMessages');
    chatMessages.innerHTML = '';

    chatHistory.forEach(msg => {
        const messageDiv = document.createElement('div');
        messageDiv.className = `chat-message ${msg.role}`;

        const bubbleDiv = document.createElement('div');
        bubbleDiv.className = `message-bubble ${msg.role}`;
        bubbleDiv.textContent = msg.text;

        messageDiv.appendChild(bubbleDiv);
        chatMessages.appendChild(messageDiv);
    });

    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showChatThinking() {
    const chatMessages = document.getElementById('chatMessages');

    const thinkingDiv = document.createElement('div');
    thinkingDiv.className = 'chat-thinking';
    thinkingDiv.id = 'thinkingIndicator';

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'thinking-bubble';

    for (let i = 0; i < 3; i++) {
        const dot = document.createElement('div');
        dot.className = 'thinking-dot';
        bubbleDiv.appendChild(dot);
    }

    thinkingDiv.appendChild(bubbleDiv);
    chatMessages.appendChild(thinkingDiv);

    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeChatThinking() {
    const thinkingIndicator = document.getElementById('thinkingIndicator');
    if (thinkingIndicator) {
        thinkingIndicator.remove();
    }
}

async function handleChatSubmit(event) {
    event.preventDefault();

    const chatInput = document.getElementById('chatInput');
    const userMessage = chatInput.value.trim();

    if (!userMessage) return;

    // Add user message to history
    chatHistory.push({
        role: 'user',
        text: userMessage
    });

    // Clear input
    chatInput.value = '';

    // Render messages
    renderChatMessages();

    // CHECK FOR API KEY ENTRY
    if (awaitingApiKey) {
        if (userMessage.length > 20) { // Simple validation
            GEMINI_API_KEY = userMessage;
            localStorage.setItem('trueSight_gemini_key', GEMINI_API_KEY);
            awaitingApiKey = false;

            chatHistory.push({
                role: 'model',
                text: "✅ API Key saved securely! Systems are now fully operational. ask me anything."
            });
            renderChatMessages();
            return;
        } else {
            chatHistory.push({
                role: 'model',
                text: "⚠️ That doesn't look like a valid key. Please paste the full Gemini API Key."
            });
            renderChatMessages();
            return;
        }
    }

    // Show thinking indicator
    isChatThinking = true;
    showChatThinking();

    // Call Gemini API
    const systemPrompt = "You are the TrueSight AI Assistant for a university final year project about Deepfake Detection. You are knowledgeable about Convolutional Neural Networks (CNNs), Transformers, Visual Question Answering (VQA), and computer vision. You explain things clearly but professionally, suitable for academic queries. If asked about the project architecture, describe a 'Hybrid XceptionNet and Transformer pipeline'.";

    const aiResponse = await callGeminiAPI(userMessage, systemPrompt);

    // Remove thinking indicator
    removeChatThinking();
    isChatThinking = false;

    // Check if response indicates missing key
    if (aiResponse === "MISSING_KEY") {
        awaitingApiKey = true;
        chatHistory.push({
            role: 'model',
            text: "⚠️ API Key not configured. Please paste your Google Gemini API Key here to activate the Neural Interface."
        });
    } else {
        // Add AI response to history
        chatHistory.push({
            role: 'model',
            text: aiResponse
        });
    }

    // Render messages
    renderChatMessages();
}

// ==========================================
// INITIALIZATION
// ==========================================
document.addEventListener('DOMContentLoaded', function () {
    // Initialize nav links
    updateNavLinks();

    // Initialize upload UI
    updateUploadUI();

    console.log('TrueSight App Initialized');
    console.log('Note: Add your Gemini API key to enable AI features');
});

// ==========================================
// UTILITY FUNCTIONS
// ==========================================

// Smooth scroll for all internal links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth'
            });
        }
    });
});

// Close mobile menu when clicking outside
document.addEventListener('click', function (event) {
    const mobileMenu = document.getElementById('mobileMenu');
    const menuBtn = document.querySelector('.mobile-menu-btn');

    if (!mobileMenu.contains(event.target) &&
        !menuBtn.contains(event.target) &&
        !mobileMenu.classList.contains('hidden')) {
        closeMobileMenu();
    }
});

// Close chat when clicking outside
document.addEventListener('click', function (event) {
    const chatWidget = document.getElementById('chatWidget');
    const chatWindow = document.getElementById('chatWindow');
    const chatButton = document.getElementById('chatButton');

    if (isChatOpen &&
        !chatWindow.contains(event.target) &&
        !chatButton.contains(event.target)) {
        // Don't close if clicking inside chat
        if (!event.target.closest('#chatWindow')) {
            toggleChat();
        }
    }
});

// Keyboard shortcuts
document.addEventListener('keydown', function (event) {
    // ESC to close chat
    if (event.key === 'Escape' && isChatOpen) {
        toggleChat();
    }

    // ESC to close mobile menu
    if (event.key === 'Escape') {
        closeMobileMenu();
    }
});

// Handle window resize
let resizeTimer;
window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
        // Close mobile menu on desktop
        if (window.innerWidth >= 768) {
            closeMobileMenu();
        }
    }, 250);
});

// Prevent form submission on enter in chat (handled by handleChatSubmit)
document.getElementById('chatForm').addEventListener('submit', handleChatSubmit);

// Add loading class to body when page loads
window.addEventListener('load', function () {
    document.body.classList.add('loaded');
});

// Console welcome message
console.log('%c TrueSight Deepfake Detection Platform ',
    'background: #0891b2; color: white; font-size: 20px; font-weight: bold; padding: 10px;');
console.log('%c Powered by Advanced AI & Neural Networks ',
    'background: #1e293b; color: #22d3ee; font-size: 12px; padding: 5px;');
console.log('');
console.log('🔍 System Status: Online');
console.log('🧠 Neural Network: Active');
console.log('✨ Gemini AI: ' + (GEMINI_API_KEY ? 'Configured' : 'Not Configured'));
console.log('');
console.log('Documentation: https://github.com/truesight');