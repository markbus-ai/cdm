// Chatbot functionality
(function() {
    const chatbotToggle = document.getElementById('chatbot-toggle');
    const chatbotWindow = document.getElementById('chatbot-window');
    const chatbotClose = document.getElementById('chatbot-close');
    const chatbotForm = document.getElementById('chatbot-form');
    const chatbotInput = document.getElementById('chatbot-input');
    const chatbotMessages = document.getElementById('chatbot-messages');

    // Generar session ID único para esta sesión
    const sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);

    // Historial de conversación para mantener contexto
    let conversationHistory = [];

    // Estado del chatbot
    let isTyping = false;
    let hasUnreadMessages = false;


    // Toggle chatbot window
    chatbotToggle.addEventListener('click', () => {
        chatbotWindow.classList.toggle('active');
        chatbotToggle.classList.toggle('active');

        if (chatbotWindow.classList.contains('active')) {
            chatbotInput.focus();
            // Limpiar notificación de mensajes no leídos
            hasUnreadMessages = false;
            chatbotToggle.classList.remove('has-notification');
        }
    });
    
    // Close chatbot
    chatbotClose.addEventListener('click', () => {
        chatbotWindow.classList.remove('active');
        chatbotToggle.classList.remove('active');
    });
    
    // Handle form submission
    chatbotForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const message = chatbotInput.value.trim();
        if (!message || isTyping) return;

        // Add user message to chat
        addMessage(message, 'user');

        // Clear input
        chatbotInput.value = '';

        // Remover sugerencias rápidas si existen
        removeSuggestions();

        // Show typing indicator
        isTyping = true;
        const typingIndicator = showTypingIndicator();
        
        try {
            // Send message to backend
            const response = await fetch('/api/chatbot', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    history: conversationHistory,
                    session_id: sessionId
                })
            });



            const data = await response.json();

            // Remove typing indicator
            typingIndicator.remove();
            isTyping = false;

            if (data.success) {
                // Add bot response to chat
                addMessage(data.message, 'bot');

                // Mostrar notificación si el chat está cerrado
                if (!chatbotWindow.classList.contains('active')) {
                    hasUnreadMessages = true;
                    chatbotToggle.classList.add('has-notification');
                }

                // Update conversation history
                conversationHistory.push({
                    role: 'user',
                    content: message
                });
                conversationHistory.push({
                    role: 'assistant',
                    content: data.message
                });

                // Limit history to last 10 messages (5 exchanges)
                if (conversationHistory.length > 10) {
                    conversationHistory = conversationHistory.slice(-10);
                }

                // Guardar historial en localStorage
                saveConversationHistory();
            } else {
                addMessage(data.message || 'Lo siento, hubo un error. Por favor, intenta nuevamente.', 'bot', true);
            }
        } catch (error) {
            console.error('Error:', error);
            typingIndicator.remove();
            isTyping = false;
            addMessage('Lo siento, no pude conectarme al servidor. Por favor, intenta nuevamente.', 'bot', true);
        }
    });
    
    // Add message to chat
    function addMessage(text, sender, isError = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `chatbot-message ${sender}-message${isError ? ' error-message' : ''}`;

        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        avatarDiv.innerHTML = sender === 'user'
            ? '<i class="fas fa-user"></i>'
            : '<i class="fas fa-robot"></i>';

        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';

        // Formatear texto con Markdown simple
        contentDiv.innerHTML = formatMessage(text);

        // Crear timestamp
        const timestamp = document.createElement('div');
        timestamp.className = 'message-timestamp';
        timestamp.textContent = getCurrentTime();

        messageDiv.appendChild(avatarDiv);
        const messageWrapper = document.createElement('div');
        messageWrapper.className = 'message-wrapper';
        messageWrapper.appendChild(contentDiv);
        messageWrapper.appendChild(timestamp);
        messageDiv.appendChild(messageWrapper);

        chatbotMessages.appendChild(messageDiv);

        // Scroll to bottom
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;

        // Add animation
        setTimeout(() => {
            messageDiv.style.opacity = '1';
            messageDiv.style.transform = 'translateY(0)';
        }, 10);
    }

    // Formatear mensaje con Markdown simple
    function formatMessage(text) {
        if (!text) return '';

        // Escapar HTML
        text = text.replace(/</g, '&lt;').replace(/>/g, '&gt;');

        // Negrita
        text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

        // Cursiva
        text = text.replace(/\*(.+?)\*/g, '<em>$1</em>');

        // Código inline
        text = text.replace(/`(.+?)`/g, '<code>$1</code>');

        // Links
        text = text.replace(/\[(.+?)\]\((.+?)\)/g, '<a href="$2" target="_blank">$1</a>');

        // Saltos de línea
        text = text.replace(/\n/g, '<br>');

        return text;
    }

    // Obtener hora actual formateada
    function getCurrentTime() {
        const now = new Date();
        const hours = now.getHours().toString().padStart(2, '0');
        const minutes = now.getMinutes().toString().padStart(2, '0');
        return `${hours}:${minutes}`;
    }
    
    // Show typing indicator
    function showTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'chatbot-message bot-message typing-indicator';
        
        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        avatarDiv.innerHTML = '<i class="fas fa-robot"></i>';
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.innerHTML = `
            <div class="typing-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
        `;
        
        typingDiv.appendChild(avatarDiv);
        typingDiv.appendChild(contentDiv);
        
        chatbotMessages.appendChild(typingDiv);
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
        
        return typingDiv;
    }
    
    // Mostrar sugerencias rápidas
    function showSuggestions() {
        const suggestions = [
            '¿Qué servicios ofrecen?',
            'Quiero hacer una consulta',
            'Ver proyectos',
            '¿Cómo los contacto?'
        ];

        const suggestionsContainer = document.createElement('div');
        suggestionsContainer.className = 'chatbot-suggestions';
        suggestionsContainer.id = 'chatbot-suggestions';

        suggestions.forEach(suggestion => {
            const btn = document.createElement('button');
            btn.className = 'suggestion-btn';
            btn.textContent = suggestion;
            btn.onclick = () => {
                chatbotInput.value = suggestion;
                chatbotForm.dispatchEvent(new Event('submit'));
            };
            suggestionsContainer.appendChild(btn);
        });

        chatbotMessages.appendChild(suggestionsContainer);
        chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
    }

    // Remover sugerencias
    function removeSuggestions() {
        const suggestions = document.getElementById('chatbot-suggestions');
        if (suggestions) {
            suggestions.remove();
        }
    }

    // Guardar historial en localStorage
    function saveConversationHistory() {
        try {
            localStorage.setItem('chatbot_history', JSON.stringify(conversationHistory));
            localStorage.setItem('chatbot_session', sessionId);
        } catch (e) {
            console.error('Error guardando historial:', e);
        }
    }

    // Cargar historial desde localStorage
    function loadConversationHistory() {
        try {
            const savedHistory = localStorage.getItem('chatbot_history');
            const savedSession = localStorage.getItem('chatbot_session');

            // Solo cargar si es de la misma sesión (mismo día)
            if (savedHistory && savedSession) {
                const savedDate = new Date(parseInt(savedSession.split('_')[1]));
                const today = new Date();

                if (savedDate.toDateString() === today.toDateString()) {
                    conversationHistory = JSON.parse(savedHistory);

                    // Recrear mensajes en la interfaz
                    conversationHistory.forEach(msg => {
                        const sender = msg.role === 'user' ? 'user' : 'bot';
                        addMessage(msg.content, sender);
                    });
                }
            }
        } catch (e) {
            console.error('Error cargando historial:', e);
        }
    }

    // Clear chat history (optional feature)
    function clearChat() {
        conversationHistory = [];
        localStorage.removeItem('chatbot_history');
        chatbotMessages.innerHTML = `
            <div class="chatbot-message bot-message">
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-wrapper">
                    <div class="message-content">
                        ¡Hola! 👋 Soy tu asistente virtual. ¿En qué puedo ayudarte hoy?
                    </div>
                    <div class="message-timestamp">${getCurrentTime()}</div>
                </div>
            </div>
        `;
        // Mostrar sugerencias después del mensaje de bienvenida
        setTimeout(showSuggestions, 500);
    }

    // Inicializar chatbot
    function initChatbot() {
        // Cargar historial si existe
        loadConversationHistory();

        // Si no hay historial, mostrar sugerencias
        if (conversationHistory.length === 0) {
            setTimeout(showSuggestions, 1000);
        }
    }

    // Inicializar cuando el DOM esté listo
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initChatbot);
    } else {
        initChatbot();
    }

    // Expose clearChat function globally if needed
    window.clearChatbot = clearChat;
})();
