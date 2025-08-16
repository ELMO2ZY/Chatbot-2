// Chatbot Frontend JavaScript
class ChatbotUI {
    constructor() {
        this.apiUrl = '/chat';
        this.healthUrl = '/health';
        this.isConnected = false;
        this.isTyping = false;
        
        // DOM Elements
        this.elements = {
            chatMessages: document.getElementById('chatMessages'),
            messageInput: document.getElementById('messageInput'),
            sendBtn: document.getElementById('sendBtn'),
            charCount: document.getElementById('charCount'),
            typingIndicator: document.getElementById('typingIndicator'),
            statusDot: document.getElementById('statusDot'),
            statusText: document.getElementById('statusText'),
            quickActions: document.getElementById('quickActions'),
            errorModal: document.getElementById('errorModal'),
            errorMessage: document.getElementById('errorMessage'),
            closeModal: document.getElementById('closeModal'),
            retryBtn: document.getElementById('retryBtn'),
            cancelBtn: document.getElementById('cancelBtn')
        };
        
        this.initializeEventListeners();
        this.checkConnection();
        this.autoResizeTextarea();
    }
    
    initializeEventListeners() {
        // Send message events
        this.elements.sendBtn.addEventListener('click', () => this.sendMessage());
        this.elements.messageInput.addEventListener('keydown', (e) => this.handleKeyPress(e));
        this.elements.messageInput.addEventListener('input', () => this.updateCharCount());
        
        // Quick action buttons
        this.elements.quickActions.addEventListener('click', (e) => {
            if (e.target.classList.contains('quick-action-btn')) {
                const message = e.target.dataset.message;
                this.elements.messageInput.value = message;
                this.updateCharCount();
                this.sendMessage();
            }
        });
        
        // Modal events
        this.elements.closeModal.addEventListener('click', () => this.hideErrorModal());
        this.elements.retryBtn.addEventListener('click', () => this.retryConnection());
        this.elements.cancelBtn.addEventListener('click', () => this.hideErrorModal());
        
        // Click outside modal to close
        this.elements.errorModal.addEventListener('click', (e) => {
            if (e.target === this.elements.errorModal) {
                this.hideErrorModal();
            }
        });
        
        // Escape key to close modal
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.elements.errorModal.style.display === 'flex') {
                this.hideErrorModal();
            }
        });
    }
    
    async checkConnection() {
        try {
            const response = await fetch(this.healthUrl);
            if (response.ok) {
                this.setConnectionStatus(true);
            } else {
                this.setConnectionStatus(false);
            }
        } catch (error) {
            this.setConnectionStatus(false);
        }
    }
    
    setConnectionStatus(connected) {
        this.isConnected = connected;
        const statusDot = this.elements.statusDot;
        const statusText = this.elements.statusText;
        
        if (connected) {
            statusDot.style.background = '#10b981';
            statusText.textContent = 'Connected';
            statusText.style.color = '#10b981';
        } else {
            statusDot.style.background = '#ef4444';
            statusText.textContent = 'Disconnected';
            statusText.style.color = '#ef4444';
        }
    }
    
    handleKeyPress(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            this.sendMessage();
        } else if (event.key === 'Escape') {
            this.elements.messageInput.blur();
        }
    }
    
    updateCharCount() {
        const length = this.elements.messageInput.value.length;
        this.elements.charCount.textContent = length;
        
        // Update send button state
        const sendBtn = this.elements.sendBtn;
        if (length > 0 && length <= 500) {
            sendBtn.disabled = false;
        } else {
            sendBtn.disabled = true;
        }
        
        // Visual feedback for character limit
        if (length > 450) {
            this.elements.charCount.style.color = '#f59e0b';
        } else if (length > 400) {
            this.elements.charCount.style.color = '#10b981';
        } else {
            this.elements.charCount.style.color = '#94a3b8';
        }
    }
    
    autoResizeTextarea() {
        const textarea = this.elements.messageInput;
        textarea.addEventListener('input', () => {
            textarea.style.height = 'auto';
            textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
        });
    }
    
    async sendMessage() {
        const message = this.elements.messageInput.value.trim();
        if (!message || this.isTyping) return;
        
        // Add user message to chat
        this.addMessage(message, 'user');
        
        // Clear input
        this.elements.messageInput.value = '';
        this.elements.messageInput.style.height = 'auto';
        this.updateCharCount();
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            const response = await this.sendToAPI(message);
            this.hideTypingIndicator();
            
            if (response.error) {
                this.showError(response.error);
            } else {
                this.addMessage(response.response, 'bot', response);
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.showError('Failed to connect to the chatbot server. Please check your connection and try again.');
        }
    }
    
    async sendToAPI(message) {
        const response = await fetch(this.apiUrl, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    }
    
    addMessage(text, sender, metadata = {}) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        
        if (sender === 'user') {
            avatar.innerHTML = '<i class="fas fa-user"></i>';
        } else {
            avatar.innerHTML = '<i class="fas fa-robot"></i>';
        }
        
        const content = document.createElement('div');
        content.className = 'message-content';
        
        const messageText = document.createElement('div');
        messageText.className = 'message-text';
        messageText.innerHTML = this.formatMessage(text);
        
        const meta = document.createElement('div');
        meta.className = 'message-meta';
        
        const time = document.createElement('span');
        time.className = 'message-time';
        time.textContent = this.formatTime(metadata.timestamp || new Date().toISOString());
        
        meta.appendChild(time);
        
        // Add method badge for bot messages
        if (sender === 'bot' && metadata.method) {
            const badge = document.createElement('span');
            badge.className = `method-badge method-${metadata.method}`;
            badge.textContent = metadata.method.toUpperCase();
            meta.appendChild(badge);
        }
        
        content.appendChild(messageText);
        content.appendChild(meta);
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);
        
        this.elements.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    formatMessage(text) {
        // Convert URLs to clickable links
        const urlRegex = /(https?:\/\/[^\s]+)/g;
        return text.replace(urlRegex, '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>');
    }
    
    formatTime(timestamp) {
        const date = new Date(timestamp);
        const now = new Date();
        const diff = now - date;
        
        if (diff < 60000) { // Less than 1 minute
            return 'Just now';
        } else if (diff < 3600000) { // Less than 1 hour
            const minutes = Math.floor(diff / 60000);
            return `${minutes}m ago`;
        } else if (diff < 86400000) { // Less than 1 day
            const hours = Math.floor(diff / 3600000);
            return `${hours}h ago`;
        } else {
            return date.toLocaleDateString();
        }
    }
    
    showTypingIndicator() {
        this.isTyping = true;
        this.elements.typingIndicator.style.display = 'flex';
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        this.isTyping = false;
        this.elements.typingIndicator.style.display = 'none';
    }
    
    scrollToBottom() {
        setTimeout(() => {
            this.elements.chatMessages.scrollTop = this.elements.chatMessages.scrollHeight;
        }, 100);
    }
    
    showError(message) {
        this.elements.errorMessage.textContent = message;
        this.elements.errorModal.style.display = 'flex';
    }
    
    hideErrorModal() {
        this.elements.errorModal.style.display = 'none';
    }
    
    async retryConnection() {
        this.hideErrorModal();
        await this.checkConnection();
        
        if (this.isConnected) {
            this.addMessage('Connection restored! You can continue chatting.', 'bot', {
                method: 'default',
                timestamp: new Date().toISOString()
            });
        } else {
            this.showError('Still unable to connect. Please check your internet connection and try again.');
        }
    }
}

// Initialize the chatbot when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ChatbotUI();
});

// Add some utility functions for debugging
window.chatbotDebug = {
    checkConnection: () => {
        fetch('/health')
            .then(response => response.json())
            .then(data => console.log('Health check:', data))
            .catch(error => console.error('Health check failed:', error));
    },
    
    getKnowledgeBase: () => {
        fetch('/api/knowledge')
            .then(response => response.json())
            .then(data => console.log('Knowledge base:', data))
            .catch(error => console.error('Knowledge base fetch failed:', error));
    }
};
