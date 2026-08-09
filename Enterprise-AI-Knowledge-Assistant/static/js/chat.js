// Interactive RAG Chatbot Client Script
document.addEventListener("DOMContentLoaded", function () {
    const chatForm = document.getElementById("chatForm");
    const userQueryInput = document.getElementById("userQueryInput");
    const chatFeed = document.getElementById("chatFeed");
    const sendBtn = document.getElementById("sendBtn");
    const clearChatBtn = document.getElementById("clearChatBtn");

    if (chatForm) {
        chatForm.addEventListener("submit", function (e) {
            e.preventDefault();
            const question = userQueryInput.value.trim();
            if (!question) return;

            // 1. Append User Message
            appendUserMessage(question);
            userQueryInput.value = "";

            // 2. Show Typing/Loading Assistant Indicator
            const loaderId = appendLoadingIndicator();
            scrollToBottom();

            sendBtn.disabled = true;

            // 3. Send AJAX Query to /chat
            fetch("/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ question: question })
            })
            .then(res => res.json())
            .then(data => {
                removeLoadingIndicator(loaderId);
                sendBtn.disabled = false;

                if (data.success) {
                    const resData = data.data;
                    appendAssistantMessage(resData.response, resData.sources, resData.retrieved_chunks);
                    updateSidebarHistory(resData.question, resData.response, resData.created_at);
                } else {
                    appendAssistantMessage("Error generating response: " + data.message, [], []);
                }
                scrollToBottom();
            })
            .catch(err => {
                removeLoadingIndicator(loaderId);
                sendBtn.disabled = false;
                appendAssistantMessage("Network connection error. Please try again.", [], []);
                scrollToBottom();
                console.error(err);
            });
        });
    }

    if (clearChatBtn) {
        clearChatBtn.addEventListener("click", function () {
            if (confirm("Clear current chat view?")) {
                chatFeed.innerHTML = `
                    <div class="chat-message assistant mb-4 d-flex gap-3">
                        <div class="avatar bg-success text-white rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width:36px; height:36px;">
                            <i class="fa-solid fa-robot"></i>
                        </div>
                        <div class="message-content bg-body-secondary p-3 rounded-4 shadow-sm max-w-75">
                            <div class="fw-bold mb-1 text-primary">Enterprise Assistant</div>
                            <p class="mb-0">Chat history cleared. Ask me any question to start a new session!</p>
                        </div>
                    </div>
                `;
            }
        });
    }

    function appendUserMessage(msg) {
        const msgHtml = `
            <div class="chat-message user mb-4 d-flex gap-3 justify-content-end">
                <div class="message-content bg-primary text-white p-3 rounded-4 shadow-sm max-w-75">
                    <div class="fw-bold mb-1 text-white-50" style="font-size:12px;">You</div>
                    <p class="mb-0">${escapeHtml(msg)}</p>
                </div>
                <div class="avatar bg-primary text-white rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width:36px; height:36px;">
                    <i class="fa-solid fa-user"></i>
                </div>
            </div>
        `;
        chatFeed.insertAdjacentHTML("beforeend", msgHtml);
    }

    function appendAssistantMessage(msg, sources, chunks) {
        let sourcesHtml = "";
        if (sources && sources.length > 0) {
            sourcesHtml += `<div class="mt-3 pt-2 border-top border-secondary-subtle small"><strong class="text-warning"><i class="fa-solid fa-book-bookmark me-1"></i> Referenced Documents:</strong><br>`;
            sources.forEach(src => {
                sourcesHtml += `<span class="badge bg-warning-subtle text-dark me-1 mt-1"><i class="fa-solid fa-file-pdf text-danger me-1"></i> ${escapeHtml(src)}</span>`;
            });
            sourcesHtml += `</div>`;
        }

        const msgHtml = `
            <div class="chat-message assistant mb-4 d-flex gap-3">
                <div class="avatar bg-success text-white rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width:36px; height:36px;">
                    <i class="fa-solid fa-robot"></i>
                </div>
                <div class="message-content bg-body-secondary p-3 rounded-4 shadow-sm max-w-75">
                    <div class="fw-bold mb-1 text-primary">Enterprise Assistant</div>
                    <div>${formatMessageContent(msg)}</div>
                    ${sourcesHtml}
                </div>
            </div>
        `;
        chatFeed.insertAdjacentHTML("beforeend", msgHtml);
    }

    function appendLoadingIndicator() {
        const id = "loader-" + Date.now();
        const loaderHtml = `
            <div class="chat-message assistant mb-4 d-flex gap-3" id="${id}">
                <div class="avatar bg-success text-white rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width:36px; height:36px;">
                    <i class="fa-solid fa-robot"></i>
                </div>
                <div class="message-content bg-body-secondary p-3 rounded-4 shadow-sm">
                    <div class="d-flex align-items-center gap-2 text-muted small">
                        <i class="fa-solid fa-spinner fa-spin"></i> Searching ChromaDB & synthesizing answer...
                    </div>
                </div>
            </div>
        `;
        chatFeed.insertAdjacentHTML("beforeend", loaderHtml);
        return id;
    }

    function removeLoadingIndicator(id) {
        const elem = document.getElementById(id);
        if (elem) elem.remove();
    }

    function scrollToBottom() {
        chatFeed.scrollTop = chatFeed.scrollHeight;
    }

    function updateSidebarHistory(q, a, ts) {
        const historyList = document.getElementById("historyList");
        const emptyMsg = document.getElementById("emptyHistoryMsg");
        if (emptyMsg) emptyMsg.remove();

        const itemHtml = `
            <div class="history-item p-2 mb-2 rounded bg-body-secondary cursor-pointer border" onclick="loadHistoricalQuery('${escapeJs(q)}', '${escapeJs(a)}')">
                <div class="small fw-bold text-truncate">${escapeHtml(q)}</div>
                <div class="small text-muted" style="font-size: 11px;">${ts || 'Just now'}</div>
            </div>
        `;
        historyList.insertAdjacentHTML("afterbegin", itemHtml);
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.innerText = text;
        return div.innerHTML;
    }

    function escapeJs(text) {
        return text.replace(/'/g, "\\'").replace(/"/g, '\\"');
    }

    function formatMessageContent(text) {
        let formatted = escapeHtml(text);
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        formatted = formatted.replace(/\n/g, '<br>');
        return formatted;
    }
});

function loadHistoricalQuery(question, response) {
    const chatFeed = document.getElementById("chatFeed");
    const userHtml = `
        <div class="chat-message user mb-4 d-flex gap-3 justify-content-end">
            <div class="message-content bg-primary text-white p-3 rounded-4 shadow-sm max-w-75">
                <div class="fw-bold mb-1 text-white-50" style="font-size:12px;">You (Historical)</div>
                <p class="mb-0">${question}</p>
            </div>
            <div class="avatar bg-primary text-white rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width:36px; height:36px;">
                <i class="fa-solid fa-user"></i>
            </div>
        </div>
    `;
    const asstHtml = `
        <div class="chat-message assistant mb-4 d-flex gap-3">
            <div class="avatar bg-success text-white rounded-circle d-flex align-items-center justify-content-center flex-shrink-0" style="width:36px; height:36px;">
                <i class="fa-solid fa-robot"></i>
            </div>
            <div class="message-content bg-body-secondary p-3 rounded-4 shadow-sm max-w-75">
                <div class="fw-bold mb-1 text-primary">Enterprise Assistant</div>
                <div>${response.replace(/\n/g, '<br>')}</div>
            </div>
        </div>
    `;
    chatFeed.insertAdjacentHTML("beforeend", userHtml + asstHtml);
    chatFeed.scrollTop = chatFeed.scrollHeight;
}
