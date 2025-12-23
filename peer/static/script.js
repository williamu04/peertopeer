// WebSocket connection
let socket = null;
let peerInfo = {};

// Global state
let lastMessageId = 0;
let autoRefresh = true;

// DOM elements
const messageForm = document.getElementById('messageForm');
const messageInput = document.getElementById('messageInput');
const messagesList = document.getElementById('messagesList');
const messageCount = document.getElementById('messageCount');
const charCount = document.getElementById('charCount');
const connectionStatus = document.getElementById('connectionStatus');
const statusIndicator = document.getElementById('statusIndicator');

// Get peer ID from HTML
function getPeerId() {
    // Prefer explicit hidden element
    const el = document.getElementById('peerId');
    if (el && el.textContent && el.textContent.trim() !== '') {
        return el.textContent.trim();
    }
    // Fallback: try to parse the visible "ID: ..." element
    const pidSpan = document.querySelector('.peer-id');
    if (pidSpan && pidSpan.textContent) {
        return pidSpan.textContent.replace(/^ID:\s*/i, '').trim() || 'unknown';
    }
    return 'unknown';
}

// Initialize WebSocket connection
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    initializeWebSocket();
});

let socketListenersInitialized = false;

function initializeWebSocket() {
    // Get the protocol (ws or wss)
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const socketUrl = `${protocol}//${window.location.host}/socket.io/`;
    console.log('Connecting to:', socketUrl);  // Debug URL
    console.log('Initializing Socket.IO with relative path');

    if (typeof io === 'undefined') {
        console.error('❌ Socket.IO library not loaded!');
        setTimeout(initializeWebSocket, 1000);  // Retry
        return;
    }
   
    socket = io({
        path: '/socket.io/',
        transports: ['polling', 'websocket'],
        timeout: 10000,
        reconnection: true,
        reconnectionAttempts: 5,
        auth: { peer_id: getPeerId() } // changed from peerid -> peer_id to match server
    });
    
    socket.on('connect', () => {
        console.log('✅ Connected:', socket.id);
        updateConnectionStatus(true);
        if (!socketListenersInitialized) {
            setupSocketListeners();
            socketListenersInitialized = true;
        }
        loadMessages();
        getStatus();
    });
}

function setupSocketListeners() {
    socket.on('connect_error', (err) => {
        console.error('❌ Connect error:', err.message, err);
        updateConnectionStatus(false);
    });
    
    socket.on('disconnect', (reason) => {
        console.log('Disconnected:', reason);
        updateConnectionStatus(false);
    });
    
    socket.on('connection_status', (data) => {
        console.log('Connection status:', data);
        peerInfo = data;
        updateConnectionDisplay();
    });
    
    // Message events
    socket.on('new_message', (data) => {
        console.log('New message received:', data);
        displayMessage(data);
        updateMessageCount();
        scrollToBottom({ smooth: true });
    });

    
    socket.on('messages_loaded', (data) => {
        console.log('Messages loaded:', data);
        messagesList.innerHTML = '';
        
        if (data.messages.length === 0) {
            messagesList.innerHTML = '<div class="no-messages">No messages yet</div>';
            messageCount.textContent = '0';
            return;
        }
        
        data.messages.slice().reverse().forEach((msg, index) => {
            displayMessage(msg);
        });
        
        messageCount.textContent = data.count;
        lastMessageId = data.count;
        
        scrollToBottom();
    });
    
    socket.on('message_sent', (data) => {
        console.log('Message sent successfully:', data);
        messageInput.value = '';
        charCount.textContent = '0/500';
    });
    
    socket.on('status_update', (data) => {
        console.log('Status update:', data);
        peerInfo = data;
        updateConnectionDisplay();
    });
    
    socket.on('error', (data) => {
        console.error('Error from server:', data);
        alert('Error: ' + (data.message || 'Unknown error'));
    });
    
    socket.on('reconnect_attempt', () => {
        console.log('Attempting to reconnect...');
        updateConnectionStatus(false);
    });
    
    socket.on('reconnect', () => {
        console.log('Reconnected to server');
        updateConnectionStatus(true);
        loadMessages();
    });

}

function setupEventListeners() {
    messageForm.addEventListener('submit', handleSendMessage);
    messageInput.addEventListener('input', updateCharCount);
}

function updateCharCount() {
    const count = messageInput.value.length;
    charCount.textContent = `${count}/500`;
}

function updateConnectionStatus(isConnected) {
    const indicator = document.querySelector('.status-indicator');
    const statusText = document.querySelector('.status-text');
    
    if (isConnected) {
        if (indicator) {
            indicator.classList.add('connected');
            indicator.classList.remove('disconnected');
        }
        if (statusText) {
            statusText.textContent = 'Connected';
            statusText.style.color = '#4CAF50';
        }
        connectionStatus.textContent = 'Online';
        connectionStatus.style.color = '#4CAF50';
    } else {
        if (indicator) {
            indicator.classList.remove('connected');
            indicator.classList.add('disconnected');
        }
        if (statusText) {
            statusText.textContent = 'Disconnected';
            statusText.style.color = '#f44336';
        }
        connectionStatus.textContent = 'Offline';
        connectionStatus.style.color = '#f44336';
    }
}

function updateConnectionDisplay() {
    const statusDiv = document.querySelector('.peer-status');
    if (statusDiv && peerInfo) {
        statusDiv.innerHTML = `
            <strong>${peerInfo.peer_name || 'Unknown'}</strong><br>
            ID: ${peerInfo.peer_id || 'unknown'}<br>
            Status: ${peerInfo.status || 'unknown'}<br>
            Messages: ${peerInfo.database_message_count || 0}<br>
            Encryption: ${peerInfo.encryption_enabled ? 'Enabled' : 'Disabled'}<br>
            Connected Clients: ${peerInfo.connected_clients || 0}
        `;
    }
}

function updateMessageCount() {
    const currentCount = parseInt(messageCount.textContent) || 0;
    messageCount.textContent = currentCount + 1;
}

async function handleSendMessage(e) {
    e.preventDefault();
    
    const text = messageInput.value.trim();
    
    if (!text) {
        alert('Please enter a message');
        return;
    }
    
    if (!socket || !socket.connected) {
        alert('Not connected to server. Please wait...');
        return;
    }
    
    socket?.emit('send_message', { text }, (response) => {
        if (response && response.error) {
            console.error('Error:', response.error);
            showTemporaryStatus('Failed to send: ' + (response.error || 'unknown'), 3000);
        }
    });
}

function loadMessages() {
    if (!socket || !socket.connected) {
        console.warn('Not connected to server');
        return;
    }
    
    socket.emit('load_messages', { limit: 100, offset: 0 });
}

function getStatus() {
    if (!socket || !socket.connected) {
        console.warn('Not connected to server');
        return;
    }
    
    socket.emit('get_status');
}

function displayMessage(message) {
    const isSent = String((message.sender_id || '').trim()) === String(getPeerId()).trim();

    const messageEl = document.createElement('div');
    messageEl.className = `message ${isSent ? 'sent' : 'received'}`;
    
    const timestamp = new Date(message.timestamp).toLocaleTimeString({
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    
    messageEl.innerHTML = `
        ${!isSent ? `<div class="sender-name">${message.sender_name || 'Unknown'}</div>` : ''}
        <div class="message-content">
            <div class="message-text">${escapeHtml(message.text)}</div>
            <div class="message-time">${timestamp}</div>
        </div>
    `;
    
    messagesList.appendChild(messageEl);
}

function scrollToBottom({ smooth = false } = {}) {
    if (!messagesList) return;
    // wait for the browser to layout the newly added elements
    requestAnimationFrame(() => {
        // primary attempt (works in most cases)
        messagesList.scrollTop = messagesList.scrollHeight;
        // also ensure the last message is visible even with flex/animations
        const last = messagesList.lastElementChild;
        if (last) {
            last.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto', block: 'end' });
        }
    });
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Fallback polling if WebSocket fails (optional)
function setupFallbackPolling() {
    console.log('Setting up fallback polling...');
    setInterval(() => {
        if (!socket || !socket.connected) {
            loadMessages();
            getStatus();
        }
    }, 5000);
}

// Setup fallback polling after a delay
setTimeout(setupFallbackPolling, 30000);
