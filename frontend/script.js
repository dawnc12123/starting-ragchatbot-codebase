// API base URL - use relative path to work from any host
const API_URL = '/api';

// Global state
let currentSessionId = null;
let chatGeneration = 0; // bumped on each new chat so late replies can be discarded

// DOM elements
let chatMessages, chatInput, sendButton, totalCourses, courseTitles;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Get DOM elements after page loads
    chatMessages = document.getElementById('chatMessages');
    chatInput = document.getElementById('chatInput');
    sendButton = document.getElementById('sendButton');
    totalCourses = document.getElementById('totalCourses');
    courseTitles = document.getElementById('courseTitles');

    setupEventListeners();
    createNewSession();
    loadCourseStats();
});

// Event Listeners
function setupEventListeners() {
    // Chat functionality
    sendButton.addEventListener('click', sendMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });

    document
        .getElementById('newChatButton')
        .addEventListener('click', createNewSession);
    document.getElementById('themeToggle').addEventListener('click', toggleTheme);

    // Suggested questions
    document.querySelectorAll('.suggested-item').forEach((button) => {
        button.addEventListener('click', (e) => {
            const question = e.target.getAttribute('data-question');
            chatInput.value = question;
            sendMessage();
        });
    });
}

// Theme Functions
let themeTransitionTimeout = null;

// Dark is the default; light is selected with data-theme="light" on <html>
function toggleTheme() {
    const root = document.documentElement;
    const theme = root.dataset.theme === 'light' ? 'dark' : 'light';

    // Animate colors only for the duration of the switch
    root.classList.add('theme-transition');
    root.dataset.theme = theme;
    clearTimeout(themeTransitionTimeout);
    themeTransitionTimeout = setTimeout(
        () => root.classList.remove('theme-transition'),
        300,
    );

    const label = `Switch to ${theme === 'light' ? 'dark' : 'light'} theme`;
    const button = document.getElementById('themeToggle');
    button.setAttribute('aria-label', label);
    button.title = label;
}

// Chat Functions
async function sendMessage() {
    const query = chatInput.value.trim();
    if (!query) return;

    const generation = chatGeneration;

    // Disable input
    chatInput.value = '';
    chatInput.disabled = true;
    sendButton.disabled = true;

    // Add user message
    addMessage(query, 'user');

    // Add loading message - create a unique container for it
    const loadingMessage = createLoadingMessage();
    chatMessages.appendChild(loadingMessage);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {
        const response = await fetch(`${API_URL}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                query: query,
                session_id: currentSessionId,
            }),
        });

        if (!response.ok) throw new Error('Query failed');

        const data = await response.json();

        // A new chat was started while waiting: drop the reply and its session
        if (generation !== chatGeneration) {
            deleteSession(data.session_id);
            return;
        }

        // Update session ID if new
        if (!currentSessionId) {
            currentSessionId = data.session_id;
        }

        // Replace loading message with response
        loadingMessage.remove();
        addMessage(data.answer, 'assistant', data.sources);
    } catch (error) {
        if (generation !== chatGeneration) return;
        // Replace loading message with error
        loadingMessage.remove();
        addMessage(`Error: ${error.message}`, 'assistant');
    } finally {
        // A stale request must not touch the new chat's input state
        if (generation === chatGeneration) {
            chatInput.disabled = false;
            sendButton.disabled = false;
            chatInput.focus();
        }
    }
}

function createLoadingMessage() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant';
    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="loading">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    `;
    return messageDiv;
}

function addMessage(content, type, sources = null, isWelcome = false) {
    const messageId = Date.now();
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}${isWelcome ? ' welcome-message' : ''}`;
    messageDiv.id = `message-${messageId}`;

    // Convert markdown to HTML for assistant messages
    const displayContent =
        type === 'assistant' ? marked.parse(content) : escapeHtml(content);

    let html = `<div class="message-content">${displayContent}</div>`;

    if (sources && sources.length > 0) {
        html += `
            <details class="sources-collapsible">
                <summary class="sources-header">Sources</summary>
                <div class="sources-content"></div>
            </details>
        `;
    }

    messageDiv.innerHTML = html;

    if (sources && sources.length > 0) {
        messageDiv
            .querySelector('.sources-content')
            .append(...sources.map(createSourceElement));
    }
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageId;
}

// Build one source entry: a link if it has a web URL, otherwise plain text
function createSourceElement({ text, url }) {
    const item = document.createElement('div');
    if (url && /^https?:\/\//i.test(url)) {
        const link = document.createElement('a');
        link.href = url;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.textContent = text;
        item.appendChild(link);
    } else {
        item.textContent = text;
    }
    return item;
}

// Helper function to escape HTML for user messages
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Removed removeMessage function - no longer needed since we handle loading differently

// Free the server-side history; best effort, so the UI never waits on it
function deleteSession(sessionId) {
    fetch(`${API_URL}/sessions/${encodeURIComponent(sessionId)}`, {
        method: 'DELETE',
    }).catch((error) => console.error('Error deleting session:', error));
}

function createNewSession() {
    if (currentSessionId) deleteSession(currentSessionId);
    currentSessionId = null; // the backend assigns a new ID on the next query
    chatGeneration++;

    chatInput.value = '';
    chatInput.disabled = false;
    sendButton.disabled = false;
    chatInput.focus();

    chatMessages.innerHTML = '';
    addMessage(
        'Welcome to the Course Materials Assistant! I can help you with questions about courses, lessons and specific content. What would you like to know?',
        'assistant',
        null,
        true,
    );
}

// Load course statistics
async function loadCourseStats() {
    try {
        console.log('Loading course stats...');
        const response = await fetch(`${API_URL}/courses`);
        if (!response.ok) throw new Error('Failed to load course stats');

        const data = await response.json();
        console.log('Course data received:', data);

        // Update stats in UI
        if (totalCourses) {
            totalCourses.textContent = data.total_courses;
        }

        // Update course titles
        if (courseTitles) {
            if (data.course_titles && data.course_titles.length > 0) {
                courseTitles.innerHTML = data.course_titles
                    .map((title) => `<div class="course-title-item">${title}</div>`)
                    .join('');
            } else {
                courseTitles.innerHTML =
                    '<span class="no-courses">No courses available</span>';
            }
        }
    } catch (error) {
        console.error('Error loading course stats:', error);
        // Set default values on error
        if (totalCourses) {
            totalCourses.textContent = '0';
        }
        if (courseTitles) {
            courseTitles.innerHTML =
                '<span class="error">Failed to load courses</span>';
        }
    }
}
