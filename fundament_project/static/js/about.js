document.addEventListener('DOMContentLoaded', function() {
    const chatMessages = document.getElementById('chatMessages');
    const chatInput = document.getElementById('chatInput');
    const sendBtn = document.getElementById('sendBtn');
    const clearHistoryBtn = document.getElementById('clearHistoryBtn');
    const suggestionBtns = document.querySelectorAll('.ai-suggestion-btn');
    
    let sessionId = localStorage.getItem('chat_session_id');
    if (!sessionId) {
        sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
        localStorage.setItem('chat_session_id', sessionId);
    }
    
    const STORAGE_KEY = 'ai_chat_messages';
    let isGenerating = false;
    
    function showCustomConfirm(message, onYes, onNo) {
        const confirmDiv = document.createElement('div');
        confirmDiv.className = 'custom-confirm';
        confirmDiv.innerHTML = `
            <div class="confirm-dialog">
                <div class="confirm-header">
                    <span>Подтверждение действия</span>
                </div>
                <div class="confirm-image">
                    <img src="/static/images/are_you_shush.png" alt="icon" onerror="this.src='/static/images/no-image.jpg'">
                </div>
                <div class="confirm-body">
                    ${message}
                </div>
                <div class="confirm-footer">
                    <button class="confirm-btn confirm-yes" id="confirmYes">Да, очистить</button>
                    <button class="confirm-btn confirm-no" id="confirmNo">Отмена</button>
                </div>
            </div>
        `;
        document.body.appendChild(confirmDiv);
        
        document.getElementById('confirmYes').addEventListener('click', function() {
            confirmDiv.remove();
            if (onYes) onYes();
        });
        document.getElementById('confirmNo').addEventListener('click', function() {
            confirmDiv.remove();
            if (onNo) onNo();
        });
    }
    
    function processLinks() {
        document.querySelectorAll('.ai-bubble a').forEach(link => {
            link.removeEventListener('click', handleLinkClick);
            link.addEventListener('click', handleLinkClick);
        });
    }
    
    function handleLinkClick(e) {
        e.preventDefault();
        const url = this.getAttribute('href');
        if (url) {
            localStorage.setItem('chat_scroll_position', chatMessages.scrollTop);
            window.location.href = url;
        }
    }
    
    function restoreScrollPosition() {
        const saved = localStorage.getItem('chat_scroll_position');
        if (saved) {
            setTimeout(() => {
                chatMessages.scrollTop = parseInt(saved);
                localStorage.removeItem('chat_scroll_position');
            }, 100);
        }
    }
    
    function loadMessages() {
        const saved = localStorage.getItem(STORAGE_KEY);
        if (saved) {
            const messages = JSON.parse(saved);
            messages.forEach(msg => {
                addMessageToChat(msg.text, msg.isUser, false);
            });
        } else {
            addMessageToChat('Здравствуйте! Я ИИ-помощник "Фундамент".\n\nЯ помогу вам подобрать строительные материалы и отвечу на вопросы.\n\n**Что вас интересует?**', false, false);
        }
        setTimeout(processLinks, 50);
    }
    
    function saveMessages() {
        const messages = [];
        document.querySelectorAll('.ai-message').forEach(msg => {
            const isUser = msg.classList.contains('user');
            const bubble = msg.querySelector('.ai-bubble');
            let text = bubble ? bubble.innerHTML : '';
            messages.push({ text: text, isUser: isUser, isHtml: true });
        });
        localStorage.setItem(STORAGE_KEY, JSON.stringify(messages));
    }
    
    function addMessageToChat(text, isUser = false, save = true) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `ai-message ${isUser ? 'user' : 'assistant'}`;
        
        const avatar = document.createElement('div');
        avatar.className = 'ai-avatar';
        
        if (isUser) {
            avatar.innerHTML = `<img src="/static/images/markИИ.png" alt="User" onerror="this.src='/static/images/no-image.jpg'">`;
        } else {
            avatar.innerHTML = `<img src="/static/images/ииииииии.png" alt="Bot" onerror="this.src='/static/images/no-image.jpg'">`;
        }
        
        const bubble = document.createElement('div');
        bubble.className = 'ai-bubble';
        
        let formattedText = text;
        formattedText = formattedText.replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2" target="_blank" class="chat-link">$1</a>');
        formattedText = formattedText.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank" class="chat-link">$1</a>');
        bubble.innerHTML = formattedText.replace(/\n/g, '<br>');
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(bubble);
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        if (save) {
            saveMessages();
            setTimeout(processLinks, 10);
        }
    }
    
    function showTypingIndicator() {
        hideTypingIndicator();
        const typingDiv = document.createElement('div');
        typingDiv.className = 'ai-message assistant';
        typingDiv.id = 'typingIndicator';
        
        const avatar = document.createElement('div');
        avatar.className = 'ai-avatar';
        avatar.innerHTML = `<img src="/static/images/ииииииии.png" alt="Bot" onerror="this.src='/static/images/no-image.jpg'">`;
        
        const bubble = document.createElement('div');
        bubble.className = 'ai-bubble ai-typing';
        bubble.innerHTML = '<span></span><span></span><span></span>';
        
        typingDiv.appendChild(avatar);
        typingDiv.appendChild(bubble);
        
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    function hideTypingIndicator() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) indicator.remove();
    }
    
    async function sendMessage(query) {
        if (!query.trim() || isGenerating) return;
        
        addMessageToChat(query, true);
        chatInput.value = '';
        
        showTypingIndicator();
        isGenerating = true;
        sendBtn.disabled = true;
        chatInput.disabled = true;
        
        try {
            const response = await fetch('/ai/chat/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: JSON.stringify({ message: query, session_id: sessionId })
            });
            
            const data = await response.json();
            hideTypingIndicator();
            
            if (data.error) {
                addMessageToChat('Извините, произошла ошибка.', false);
            } else {
                addMessageToChat(data.response, false);
            }
        } catch (error) {
            hideTypingIndicator();
            addMessageToChat('Ошибка соединения. Попробуйте позже.', false);
        } finally {
            isGenerating = false;
            sendBtn.disabled = false;
            chatInput.disabled = false;
            chatInput.focus();
        }
    }
    
    function clearHistory() {
        showCustomConfirm('Вы уверены, что хотите очистить историю чата?', async function() {
            try {
                await fetch('/ai/clear/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken')
                    },
                    body: JSON.stringify({ session_id: sessionId })
                });
            } catch(e) {}
            
            sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            localStorage.setItem('chat_session_id', sessionId);
            localStorage.removeItem(STORAGE_KEY);
            
            chatMessages.innerHTML = '';
            addMessageToChat('Здравствуйте! Я ИИ-помощник "Фундамент".\n\nЯ помогу вам подобрать строительные материалы и отвечу на вопросы.\n\n**Что вас интересует?**', false, false);
        });
    }
    
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    
    window.addEventListener('pageshow', function(event) {
        if (event.persisted) {
            setTimeout(() => {
                processLinks();
                restoreScrollPosition();
            }, 100);
        }
    });
    
    document.addEventListener('visibilitychange', function() {
        if (!document.hidden) {
            setTimeout(processLinks, 100);
        }
    });
    
    sendBtn.addEventListener('click', () => sendMessage(chatInput.value));
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage(chatInput.value);
    });
    clearHistoryBtn.addEventListener('click', clearHistory);
    suggestionBtns.forEach(btn => {
        btn.addEventListener('click', () => sendMessage(btn.getAttribute('data-query')));
    });
    
    loadMessages();
});