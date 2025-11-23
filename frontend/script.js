// API Base URL
const API_BASE = window.location.origin;

// DOM Elements
const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const resetBtn = document.getElementById('resetBtn');
const guestIdInput = document.getElementById('guestId');
const dietaryRestrictionsInput = document.getElementById('dietaryRestrictions');
const allergensInput = document.getElementById('allergens');
const orderHistoryDiv = document.getElementById('orderHistory');

// Event Listeners
sendBtn.addEventListener('click', sendMessage);
messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});
resetBtn.addEventListener('click', resetConversation);

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Initialization complete
});

// Send message to agent
async function sendMessage() {
    const message = messageInput.value.trim();
    if (!message) return;

    const guestId = guestIdInput.value;
    
    // Build context from user inputs
    const context = {};
    const dietary = dietaryRestrictionsInput.value.trim();
    const allergens = allergensInput.value.trim();
    
    if (dietary) {
        context.dietary_restrictions = dietary.split(',').map(s => s.trim());
    }
    if (allergens) {
        context.allergens = allergens.split(',').map(s => s.trim());
    }

    // Display user message
    addMessage('user', message);
    messageInput.value = '';
    sendBtn.disabled = true;

    // Show loading indicator
    const loadingId = addLoadingMessage();

    try {
        const response = await fetch(`${API_BASE}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                guest_id: guestId,
                message: message,
                context: Object.keys(context).length > 0 ? context : null
            })
        });

        const data = await response.json();
        
        // Remove loading indicator
        removeLoadingMessage(loadingId);

        if (data.success) {
            addMessage('bot', data.message);
        } else {
            addMessage('bot', `Error: ${data.message}`);
        }
    } catch (error) {
        removeLoadingMessage(loadingId);
        addMessage('bot', `Sorry, I encountered an error: ${error.message}`);
    } finally {
        sendBtn.disabled = false;
        messageInput.focus();
    }
}

// Add message to chat
function addMessage(role, content) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role === 'user' ? 'user-message' : 'bot-message'}`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    const label = role === 'user' ? 'You' : 'Agent';
    contentDiv.innerHTML = `<strong>${label}:</strong> ${formatMessage(content)}`;
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Format message content (preserve line breaks)
function formatMessage(text) {
    return text.replace(/\n/g, '<br>');
}

// Add loading message
function addLoadingMessage() {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message';
    messageDiv.id = 'loading-message';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.innerHTML = '<strong>Agent:</strong> <span class="loading"></span> Thinking...';
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return 'loading-message';
}

// Remove loading message
function removeLoadingMessage(id) {
    const loadingMsg = document.getElementById(id);
    if (loadingMsg) {
        loadingMsg.remove();
    }
}

// Reset conversation
async function resetConversation() {
    if (!confirm('Are you sure you want to reset the conversation?')) return;

    const guestId = guestIdInput.value;

    try {
        const response = await fetch(`${API_BASE}/api/conversation/reset`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ guest_id: guestId })
        });

        const data = await response.json();
        
        if (data.success) {
            // Clear chat messages
            chatMessages.innerHTML = `
                <div class="message bot-message">
                    <div class="message-content">
                        <strong>Agent:</strong> Welcome! I'm your room service assistant. How may I help you today? 
                        You can ask me about our menu, dietary options, or place an order.
                    </div>
                </div>
            `;
        } else {
            alert('Failed to reset conversation');
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

// Load order history
async function loadOrderHistory() {
    const guestId = guestIdInput.value;

    try {
        const response = await fetch(`${API_BASE}/api/orders/history`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ guest_id: guestId })
        });

        const data = await response.json();
        
        if (data.success && data.orders.length > 0) {
            orderHistoryDiv.innerHTML = data.orders.map(order => `
                <div class="order-item">
                    <strong>Order #${order.order_id || 'N/A'}</strong>
                    <div>Items: ${order.items.map(item => `${item.name} (${item.quantity})`).join(', ')}</div>
                    <div>Total: ₹${order.total_price}</div>
                    <div style="font-size: 0.8rem; color: #666; margin-top: 5px;">
                        ${new Date(order.created_at).toLocaleString()}
                    </div>
                </div>
            `).join('');
        } else {
            orderHistoryDiv.innerHTML = '<p class="no-orders">No orders yet</p>';
        }
    } catch (error) {
        console.error('Error loading order history:', error);
    }
}

// Quick message function
function sendQuickMessage(message) {
    messageInput.value = message;
    sendMessage();
}

// Make sendQuickMessage available globally
window.sendQuickMessage = sendQuickMessage;
