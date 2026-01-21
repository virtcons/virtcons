// Chatbot functionality
(function() {
    'use strict';

    // Wait for DOM to be ready
    document.addEventListener('DOMContentLoaded', function() {
        const chatMessages = document.getElementById('chatMessages');
        const chatForm = document.getElementById('chatForm');
        const userInput = document.getElementById('userInput');
        
        if (!chatForm) {
            console.error('Chatbot form not found');
            return;
        }
        
        const chatbotApiUrl = chatForm.dataset.apiUrl || '/api/chatbot/';
        let currentChatId = chatForm.dataset.chatId || null;

        if (!chatMessages || !chatForm || !userInput) {
            console.error('Chatbot elements not found');
            return;
        }
        
        // Обрабатываем markdown для сохраненных сообщений бота
        document.querySelectorAll('.bot-message-content').forEach(function(el) {
            // Если содержимое еще не обработано (нет HTML тегов), обрабатываем как markdown
            if (el.children.length === 0 && el.textContent.trim()) {
                const markdown = el.textContent;
                el.innerHTML = parseMarkdown(markdown);
            }
        });

        // Обработчик создания нового чата
        const btnNewChat = document.getElementById('btnNewChat');
        if (btnNewChat) {
            btnNewChat.addEventListener('click', async function() {
                await createNewChat();
            });
        }

        // Обработчики удаления чатов
        document.querySelectorAll('.chat-delete').forEach(btn => {
            btn.addEventListener('click', async function(e) {
                e.preventDefault();
                e.stopPropagation();
                const chatId = this.dataset.chatId;
                if (confirm('Удалить этот чат?')) {
                    await deleteChat(chatId);
                }
            });
        });

        chatForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const message = userInput.value.trim();
            if (!message) return;

            // Добавляем сообщение пользователя
            addMessage('user', message);
            userInput.value = '';

            // Показываем индикатор загрузки
            const loadingId = addLoadingMessage();

            try {
                const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
                const response = await fetch(chatbotApiUrl, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrfToken
                    },
                    body: JSON.stringify({ 
                        message: message,
                        chat_id: currentChatId
                    })
                });

                let data;
                try {
                    data = await response.json();
                } catch (jsonError) {
                    removeLoadingMessage(loadingId);
                    addMessage('bot', 'Извините, произошла ошибка при обработке ответа сервера.');
                    return;
                }

                // Удаляем индикатор загрузки
                removeLoadingMessage(loadingId);

                if (response.ok) {
                    // Проверяем, есть ли ответ или ошибка
                    if (data.response) {
                        // Обновляем chat_id если он был создан
                        if (data.chat_id && !currentChatId) {
                            currentChatId = data.chat_id;
                            chatForm.dataset.chatId = currentChatId;
                            // Обновляем URL без перезагрузки страницы
                            window.history.pushState({}, '', `/chatbot/${currentChatId}/`);
                            // Обновляем активный чат в списке
                            updateActiveChat(currentChatId);
                        }
                        // Генерируем уникальный ID для сообщения
                        const messageId = 'msg_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
                        addMessage('bot', data.response, messageId);
                    } else if (data.error) {
                        addMessage('bot', data.error);
                    } else {
                        addMessage('bot', 'Извините, получен неожиданный формат ответа от сервера.');
                    }
                } else {
                    // Сервер вернул ошибку
                    const errorMessage = data.error || data.response || 'Неизвестная ошибка';
                    addMessage('bot', 'Извините, произошла ошибка: ' + errorMessage);
                }
            } catch (error) {
                removeLoadingMessage(loadingId);
                addMessage('bot', 'Извините, произошла ошибка при отправке запроса: ' + error.message);
            }
        });

        function addMessage(type, text, messageId = null) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            if (messageId) {
                messageDiv.dataset.messageId = messageId;
            }
            
            const headerDiv = document.createElement('div');
            headerDiv.className = 'message-header';
            headerDiv.textContent = type === 'user' ? 'Вы' : 'Консультант:';
            
            const contentDiv = document.createElement('div');
            contentDiv.className = 'message-content';
            
            // Для бота используем markdown, для пользователя - обычный текст
            if (type === 'bot') {
                contentDiv.innerHTML = parseMarkdown(text);
            } else {
                contentDiv.textContent = text;
            }
            
            messageDiv.appendChild(headerDiv);
            messageDiv.appendChild(contentDiv);
            
            // Добавляем кнопки лайк/дизлайк для ответов бота
            if (type === 'bot' && messageId) {
                const feedbackDiv = document.createElement('div');
                feedbackDiv.className = 'message-feedback';
                
                const likeBtn = document.createElement('button');
                likeBtn.className = 'feedback-btn feedback-like';
                likeBtn.innerHTML = '👍';
                likeBtn.title = 'Полезный ответ';
                likeBtn.onclick = () => handleFeedback(messageId, 'like', text);
                
                const dislikeBtn = document.createElement('button');
                dislikeBtn.className = 'feedback-btn feedback-dislike';
                dislikeBtn.innerHTML = '👎';
                dislikeBtn.title = 'Не полезный ответ';
                dislikeBtn.onclick = () => handleFeedback(messageId, 'dislike', text);
                
                feedbackDiv.appendChild(likeBtn);
                feedbackDiv.appendChild(dislikeBtn);
                messageDiv.appendChild(feedbackDiv);
            }
            
            chatMessages.appendChild(messageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        function handleFeedback(messageId, type, botMessage) {
            if (type === 'like') {
                // Просто отправляем лайк
                sendFeedback(messageId, 'like', botMessage, '');
            } else if (type === 'dislike') {
                // Показываем модальное окно для ввода правильного ответа
                showFeedbackModal(messageId, botMessage);
            }
        }
        
        function showFeedbackModal(messageId, botMessage) {
            // Создаем модальное окно
            const modal = document.createElement('div');
            modal.className = 'feedback-modal';
            modal.id = 'feedbackModal';
            
            const modalContent = document.createElement('div');
            modalContent.className = 'feedback-modal-content';
            
            const modalHeader = document.createElement('div');
            modalHeader.className = 'feedback-modal-header';
            modalHeader.innerHTML = '<h3>Обратная связь</h3><span class="feedback-modal-close">&times;</span>';
            
            const modalBody = document.createElement('div');
            modalBody.className = 'feedback-modal-body';
            modalBody.innerHTML = `
                <p>Пожалуйста, укажите правильный ответ (или оставьте пустым, если не знаете):</p>
                <textarea id="feedbackCorrectAnswer" class="feedback-textarea" placeholder="Введите правильный ответ..."></textarea>
            `;
            
            const modalFooter = document.createElement('div');
            modalFooter.className = 'feedback-modal-footer';
            const submitBtn = document.createElement('button');
            submitBtn.className = 'btn btn-primary';
            submitBtn.textContent = 'Отправить';
            submitBtn.onclick = () => {
                const correctAnswer = document.getElementById('feedbackCorrectAnswer').value.trim();
                sendFeedback(messageId, 'dislike', botMessage, correctAnswer);
                modal.remove();
            };
            const cancelBtn = document.createElement('button');
            cancelBtn.className = 'btn btn-secondary';
            cancelBtn.textContent = 'Отмена';
            cancelBtn.onclick = () => modal.remove();
            
            modalFooter.appendChild(submitBtn);
            modalFooter.appendChild(cancelBtn);
            
            modalContent.appendChild(modalHeader);
            modalContent.appendChild(modalBody);
            modalContent.appendChild(modalFooter);
            modal.appendChild(modalContent);
            
            document.body.appendChild(modal);
            
            // Закрытие по клику на крестик или вне модального окна
            modalHeader.querySelector('.feedback-modal-close').onclick = () => modal.remove();
            modal.onclick = (e) => {
                if (e.target === modal) modal.remove();
            };
        }
        
        async function sendFeedback(messageId, type, botMessage, correctAnswer) {
            try {
                const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
                const response = await fetch('/api/chatbot/feedback/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrfToken
                    },
                    body: JSON.stringify({
                        message_id: messageId,
                        feedback_type: type,
                        bot_message: botMessage,
                        correct_answer: correctAnswer
                    })
                });
                
                if (response.ok) {
                    // Визуальная обратная связь
                    const messageDiv = document.querySelector(`[data-message-id="${messageId}"]`);
                    if (messageDiv) {
                        const feedbackDiv = messageDiv.querySelector('.message-feedback');
                        if (feedbackDiv) {
                            feedbackDiv.innerHTML = type === 'like' ? 
                                '<span class="feedback-sent">✓ Спасибо за отзыв!</span>' : 
                                '<span class="feedback-sent">✓ Отзыв отправлен</span>';
                        }
                    }
                }
            } catch (error) {
                console.error('Ошибка при отправке отзыва:', error);
            }
        }

        function parseMarkdown(text) {
            if (!text) return '';
            
            let html = text;
            
            // Сначала обрабатываем code blocks (чтобы не трогать код внутри)
            const codeBlocks = [];
            html = html.replace(/```([\s\S]*?)```/g, function(match, code) {
                const id = 'CODEBLOCK_' + codeBlocks.length;
                codeBlocks.push(escapeHtml(code));
                return id;
            });
            
            // Inline code
            const inlineCodes = [];
            html = html.replace(/`([^`\n]+?)`/g, function(match, code) {
                const id = 'INLINECODE_' + inlineCodes.length;
                inlineCodes.push(escapeHtml(code));
                return id;
            });
            
            // Экранируем HTML
            html = escapeHtml(html);
            
            // Восстанавливаем inline code
            inlineCodes.forEach(function(code, index) {
                html = html.replace('INLINECODE_' + index, '<code>' + code + '</code>');
            });
            
            // Восстанавливаем code blocks
            codeBlocks.forEach(function(code, index) {
                html = html.replace('CODEBLOCK_' + index, '<pre><code>' + code + '</code></pre>');
            });
            
            // Заголовки (обрабатываем от большего к меньшему, чтобы избежать конфликтов)
            html = html.replace(/^###### (.*$)/gim, '<h6>$1</h6>');
            html = html.replace(/^##### (.*$)/gim, '<h5>$1</h5>');
            html = html.replace(/^#### (.*$)/gim, '<h4>$1</h4>');
            html = html.replace(/^### (.*$)/gim, '<h3>$1</h3>');
            html = html.replace(/^## (.*$)/gim, '<h2>$1</h2>');
            html = html.replace(/^# (.*$)/gim, '<h1>$1</h1>');
            
            // Bold: **text** или __text__ (обрабатываем первыми)
            html = html.replace(/\*\*([^*]+?)\*\*/g, '<strong>$1</strong>');
            html = html.replace(/__(.+?)__/g, '<strong>$1</strong>');
            
            // Italic: *text* или _text_ (обрабатываем после bold)
            html = html.replace(/\*([^*\n]+?)\*/g, '<em>$1</em>');
            html = html.replace(/_([^_\n]+?)_/g, '<em>$1</em>');
            
            // Списки (unordered) - обрабатываем построчно
            const lines = html.split('\n');
            let inList = false;
            let listItems = [];
            let processedLines = [];
            
            lines.forEach(function(line) {
                const listMatch = line.match(/^[\*\-] (.+)$/);
                if (listMatch) {
                    if (!inList) {
                        inList = true;
                    }
                    listItems.push('<li>' + listMatch[1] + '</li>');
                } else {
                    if (inList && listItems.length > 0) {
                        processedLines.push('<ul>' + listItems.join('') + '</ul>');
                        listItems = [];
                        inList = false;
                    }
                    processedLines.push(line);
                }
            });
            
            if (inList && listItems.length > 0) {
                processedLines.push('<ul>' + listItems.join('') + '</ul>');
            }
            
            html = processedLines.join('\n');
            
            // Списки (ordered)
            let orderedListItems = [];
            const orderedLines = html.split('\n');
            let inOrderedList = false;
            let processedLinesOrdered = [];
            
            orderedLines.forEach(function(line) {
                const orderedMatch = line.match(/^\d+\. (.+)$/);
                if (orderedMatch) {
                    if (!inOrderedList) {
                        inOrderedList = true;
                    }
                    orderedListItems.push('<li>' + orderedMatch[1] + '</li>');
                } else {
                    if (inOrderedList && orderedListItems.length > 0) {
                        processedLinesOrdered.push('<ol>' + orderedListItems.join('') + '</ol>');
                        orderedListItems = [];
                        inOrderedList = false;
                    }
                    processedLinesOrdered.push(line);
                }
            });
            
            if (inOrderedList && orderedListItems.length > 0) {
                processedLinesOrdered.push('<ol>' + orderedListItems.join('') + '</ol>');
            }
            
            html = processedLinesOrdered.join('\n');
            
            // Blockquotes
            html = html.replace(/^> (.+)$/gim, '<blockquote>$1</blockquote>');
            
            // Ссылки: [text](url)
            html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
            
            // Горизонтальная линия
            html = html.replace(/^---$/gim, '<hr>');
            
            // Обрабатываем переносы строк
            // Разбиваем на параграфы по двойным переносам
            const paragraphs = html.split(/\n\n+/);
            html = paragraphs.map(function(p) {
                p = p.trim();
                if (!p) return '';
                // Если это уже HTML тег (h1, h2, ul, ol, pre, blockquote), не оборачиваем в <p>
                if (/^<(h[1-6]|ul|ol|pre|blockquote|hr)/.test(p)) {
                    return p;
                }
                // Заменяем одиночные переносы на <br>
                p = p.replace(/\n/g, '<br>');
                return '<p>' + p + '</p>';
            }).filter(function(p) { return p; }).join('');
            
            return html;
        }

        function addLoadingMessage() {
            const loadingDiv = document.createElement('div');
            loadingDiv.className = 'message bot loading';
            loadingDiv.id = 'loading-message';
            loadingDiv.textContent = 'Консультант печатает';
            chatMessages.appendChild(loadingDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
            return 'loading-message';
        }

        function removeLoadingMessage(id) {
            const loadingDiv = document.getElementById(id);
            if (loadingDiv) {
                loadingDiv.remove();
            }
        }

        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }

        async function createNewChat() {
            try {
                const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
                const response = await fetch('/api/chatbot/create/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrfToken
                    },
                    body: JSON.stringify({ title: 'Новый чат' })
                });

                const data = await response.json();
                if (response.ok && data.chat_id) {
                    // Переходим на новый чат
                    window.location.href = `/chatbot/${data.chat_id}/`;
                } else {
                    alert('Ошибка при создании чата: ' + (data.error || 'Неизвестная ошибка'));
                }
            } catch (error) {
                alert('Ошибка при создании чата: ' + error.message);
            }
        }

        async function deleteChat(chatId) {
            try {
                const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
                const response = await fetch(`/api/chatbot/${chatId}/delete/`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': csrfToken
                    }
                });

                const data = await response.json();
                if (response.ok) {
                    // Если удалили текущий чат, переходим на главную страницу чата
                    if (currentChatId == chatId) {
                        window.location.href = '/chatbot/';
                    } else {
                        // Удаляем элемент из списка
                        const chatItem = document.querySelector(`[data-chat-id="${chatId}"]`);
                        if (chatItem) {
                            chatItem.remove();
                        }
                    }
                } else {
                    alert('Ошибка при удалении чата: ' + (data.error || 'Неизвестная ошибка'));
                }
            } catch (error) {
                alert('Ошибка при удалении чата: ' + error.message);
            }
        }

        function updateActiveChat(chatId) {
            // Убираем активный класс со всех чатов
            document.querySelectorAll('.chat-item').forEach(item => {
                item.classList.remove('active');
            });
            // Добавляем активный класс к текущему чату
            const activeChat = document.querySelector(`[data-chat-id="${chatId}"]`);
            if (activeChat) {
                activeChat.classList.add('active');
            }
        }
    });
})();
