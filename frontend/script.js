const API_URL = "https://knowbaseai.onrender.com";

const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const messagesContainer = document.getElementById("messages");
const sendBtn = document.getElementById("sendBtn");

const fileInput = document.getElementById("fileInput");
const uploadBtn = document.getElementById("uploadBtn");
const welcomeUploadBtn = document.getElementById("welcomeUploadBtn");

const chatView = document.getElementById("chatView");
const documentsView = document.getElementById("documentsView");
const welcomeScreen = document.getElementById("welcomeScreen");

const documentList = document.getElementById("documentList");
const sidebarDocuments = document.getElementById("sidebarDocuments");

const documentCount = document.getElementById("documentCount");
const chunkCount = document.getElementById("chunkCount");
const documentListCount = document.getElementById("documentListCount");

const toast = document.getElementById("toast");
const app = document.getElementById("app");
const sidebarToggle = document.getElementById("sidebarToggle");
const sidebarBackdrop = document.getElementById("sidebarBackdrop");

let documents = [];
let chats = [];
let currentChat = null;
let isSending = false;

const STORAGE_KEYS = {
    activeChat: "knowledgebase_active_chat",
    activeView: "knowledgebase_active_view",
    sidebarCollapsed: "knowledgebase_sidebar_collapsed"
};

// Restore desktop sidebar state.
const savedSidebarState = localStorage.getItem(
    STORAGE_KEYS.sidebarCollapsed
);

if (savedSidebarState === "true") {
    app.classList.add("sidebar-collapsed");
}
 

// API REQUEST

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(`${API_URL}${endpoint}`, options);
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
    }

    return data;
}

function jsonOptions(method, body) {
    return {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
    };
}


// NOTIFICATIONS

function showToast(message) {
    if (!toast) return;

    toast.textContent = message;
    toast.classList.add("show");

    setTimeout(() => toast.classList.remove("show"), 3000);
}


// HELPERS

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

function displayFilename(filename) {
    return filename.replace(/^[a-f0-9]{32}_/i, "");
}

function scrollMessagesToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}


// RESPONSIVE SIDEBAR

function closeMobileSidebar() {
    app.classList.remove("sidebar-open");
}

sidebarToggle.addEventListener("click", () => {
    const isMobile = window.matchMedia("(max-width: 700px)").matches;

    if (isMobile) {
        app.classList.toggle("sidebar-open");
    } else {
        app.classList.toggle("sidebar-collapsed");

        localStorage.setItem(
            STORAGE_KEYS.sidebarCollapsed,
            String(app.classList.contains("sidebar-collapsed"))
        );
    }

    sidebarToggle.setAttribute(
        "aria-expanded",
        String(
            isMobile
                ? app.classList.contains("sidebar-open")
                : !app.classList.contains("sidebar-collapsed")
        )
    );
});

sidebarBackdrop.addEventListener("click", closeMobileSidebar);

document.addEventListener("keydown", event => {
    if (event.key === "Escape") {
        closeMobileSidebar();
    }
});


// NAVIGATION

function switchView(view) {
    closeMobileSidebar();

    const isChat = view === "chat";

    localStorage.setItem(STORAGE_KEYS.activeView, view);

    chatView.classList.toggle("active", isChat);
    documentsView.classList.toggle("active", !isChat);

    document.getElementById("pageTitle").textContent =
        isChat ? "AI Assistant" : "Documents";

    document.getElementById("currentView").textContent =
        isChat ? "AI Assistant" : "Documents";

    document.querySelectorAll(".nav-item").forEach(button => {
        button.classList.toggle("active", button.dataset.view === view);
    });

    if (isChat) {
        loadChats();
    } else {
        loadDocuments();
    }
}

document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => {
        switchView(button.dataset.view);
    });
});


// NEW CHAT BUTTON

document.getElementById("newChatBtn").addEventListener("click", () => {
    currentChat = null;

    localStorage.removeItem(STORAGE_KEYS.activeChat);

    messagesContainer.innerHTML = "";
    messageInput.value = "";
    welcomeScreen.style.display = "block";

    updateChatHeader(null);
    switchView("chat");

    showToast("Choose a document to start a new chat.");
});


// DOCUMENT UPLOAD

function openFilePicker() {
    fileInput.click();
}

uploadBtn.addEventListener("click", openFilePicker);
welcomeUploadBtn.addEventListener("click", openFilePicker);

fileInput.addEventListener("change", async () => {
    const file = fileInput.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    showToast("Uploading and processing document...");

    try {
        const result = await apiRequest("/documents/upload", {
            method: "POST",
            body: formData
        });

        showToast(`${result.original_filename} uploaded successfully.`);

        fileInput.value = "";

        await loadDocuments();
        switchView("documents");

    } catch (error) {
        showToast(error.message);
        fileInput.value = "";
    }
});


// LOAD DOCUMENTS

async function loadDocuments() {
    try {
        const result = await apiRequest("/documents");

        documents = result.documents || [];
        renderDocuments();

    } catch (error) {
        console.error("Document loading failed:", error);
        showToast("Failed to load documents.");
    }
}


// RENDER DOCUMENTS

function renderDocuments() {
    const totalChunks = documents.reduce(
        (total, document) => total + document.chunks,
        0
    );

    documentCount.textContent = documents.length;
    chunkCount.textContent = totalChunks;

    documentListCount.textContent =
        `${documents.length} file${documents.length === 1 ? "" : "s"}`;

    if (!documents.length) {
        documentList.innerHTML = `
            <div class="empty-documents">
                <div>▤</div>
                <h3>No documents yet</h3>
                <p>Upload PDF, DOCX, TXT or Markdown files to get started.</p>
            </div>
        `;
        return;
    }

    documentList.innerHTML = documents.map(document => `
        <div class="document-row">
            <div class="file-icon">▤</div>

            <div class="document-info">
                <strong>${escapeHTML(displayFilename(document.filename))}</strong>
                <span>${document.chunks} text chunks indexed</span>
            </div>

            <div class="document-actions">
                <button
                    class="preview-btn"
                    data-filename="${encodeURIComponent(document.filename)}"
                >Read</button>

                <button
                    class="start-chat-btn"
                    data-filename="${encodeURIComponent(document.filename)}"
                >Chat</button>

                <button
                    class="delete-btn"
                    data-filename="${encodeURIComponent(document.filename)}"
                >Delete</button>
            </div>
        </div>
    `).join("");
}


// DOCUMENT ACTIONS

documentList.addEventListener("click", async event => {
    const previewButton = event.target.closest(".preview-btn");
    const chatButton = event.target.closest(".start-chat-btn");
    const deleteButton = event.target.closest(".delete-btn");

    if (previewButton) {
        const filename = decodeURIComponent(previewButton.dataset.filename);
        await previewDocument(filename);
    }

    if (chatButton) {
        const filename = decodeURIComponent(chatButton.dataset.filename);
        await createChat(filename);
    }

    if (deleteButton) {
        const filename = decodeURIComponent(deleteButton.dataset.filename);
        await removeDocument(filename);
    }
});


// DOCUMENT PREVIEW

async function previewDocument(filename) {
    try {
        const preview = await apiRequest(
            `/documents/${encodeURIComponent(filename)}/preview`
        );

        const modal = documentPreviewModal();

        modal.querySelector(".preview-title").textContent =
            displayFilename(preview.filename);

        modal.querySelector(".preview-content").textContent =
            preview.content || "No readable text found.";

        modal.classList.add("show");

    } catch (error) {
        showToast(error.message);
    }
}

function documentPreviewModal() {
    let modal = document.getElementById("documentPreviewModal");

    if (modal) return modal;

    modal = document.createElement("div");
    modal.id = "documentPreviewModal";
    modal.className = "preview-modal";

    modal.innerHTML = `
        <div class="preview-panel">
            <div class="preview-heading">
                <strong class="preview-title">Document preview</strong>
                <button class="close-preview">✕</button>
            </div>
            <pre class="preview-content"></pre>
        </div>
    `;

    document.body.appendChild(modal);

    modal.querySelector(".close-preview").addEventListener("click", () => {
        modal.classList.remove("show");
    });

    modal.addEventListener("click", event => {
        if (event.target === modal) {
            modal.classList.remove("show");
        }
    });

    return modal;
}


// DELETE DOCUMENT

async function removeDocument(filename) {
    if (!confirm(`Delete ${displayFilename(filename)}?`)) return;

    try {
        await apiRequest(
            `/documents/${encodeURIComponent(filename)}`,
            { method: "DELETE" }
        );

        if (currentChat?.document_filename === filename) {
            currentChat = null;

            localStorage.removeItem(STORAGE_KEYS.activeChat);

            messagesContainer.innerHTML = "";
            welcomeScreen.style.display = "block";
            updateChatHeader(null);
        }

        await loadDocuments();
        await loadChats();

        showToast("Document deleted successfully.");

    } catch (error) {
        showToast(error.message);
    }
}


// CHAT HEADER

function updateChatHeader(chat) {
    const header = document.getElementById("activeChatHeader");

    if (!chat) {
        header.innerHTML = `
            <span>Select a document to start chatting.</span>
        `;
        return;
    }

    header.innerHTML = `
        <div>
            <strong>${escapeHTML(chat.title)}</strong>
            <span>
                Document: ${escapeHTML(
                    displayFilename(chat.document_filename)
                )}
            </span>
        </div>

        <button id="renameActiveChatBtn" type="button">
            Rename
        </button>
    `;

    document.getElementById("renameActiveChatBtn")
        .addEventListener("click", () => {
            renameChat(chat.id, chat.title);
        });
}


// CREATE CHAT

async function createChat(filename) {
    try {
        const result = await apiRequest("/chats", jsonOptions("POST", {
            document_filename: filename
        }));

        currentChat = result.chat;

        await loadChats();
        await openChat(currentChat.id);

        switchView("chat");
        showToast("New document chat created.");

    } catch (error) {
        showToast(error.message);
    }
}


// LOAD CHATS

async function loadChats() {
    try {
        const result = await apiRequest("/chats");

        chats = result.chats || [];
        renderChats();

    } catch (error) {
        console.error("Chat loading failed:", error);
    }
}


// RENDER SIDEBAR CHAT LIST

function renderChats() {
    if (!sidebarDocuments) return;

    if (!chats.length) {
        sidebarDocuments.innerHTML = `
            <p class="empty-sidebar">No conversations yet. Start one from Documents.</p>
        `;
        return;
    }

    sidebarDocuments.innerHTML = chats.map(chat => `
        <div class="sidebar-document chat-sidebar-item
            ${currentChat?.id === chat.id ? "selected" : ""}"
            data-chat-id="${escapeHTML(chat.id)}">

            <button class="open-chat-btn" data-chat-id="${escapeHTML(chat.id)}">
                <span>▤</span>
                <span class="chat-sidebar-info">
                    <strong>${escapeHTML(chat.title)}</strong>
                    <small>${escapeHTML(displayFilename(chat.document_filename))}</small>
                </span>
            </button>

            <button class="chat-menu-btn" data-chat-id="${escapeHTML(chat.id)}"
                title="Chat options">⋯</button>
        </div>
    `).join("");
}

sidebarDocuments.addEventListener("click", async event => {
    const openButton = event.target.closest(".open-chat-btn");
    const menuButton = event.target.closest(".chat-menu-btn");

    if (openButton) {
        await openChat(openButton.dataset.chatId);
    }

    if (menuButton) {
        const chatId = menuButton.dataset.chatId;

        const action = prompt(
            "Type R to rename this chat or D to delete it."
        );

        if (action?.toLowerCase() === "r") {
            const chat = chats.find(item => item.id === chatId);
            if (chat) await renameChat(chatId, chat.title);
        }

        if (action?.toLowerCase() === "d") {
            await removeChat(chatId);
        }
    }
});


// OPEN CHAT

async function openChat(chatId) {
    try {
        const result = await apiRequest(`/chats/${encodeURIComponent(chatId)}`);

        currentChat = result.chat;

        localStorage.setItem(STORAGE_KEYS.activeChat, chatId);

        messagesContainer.innerHTML = "";
        welcomeScreen.style.display = "none";

        updateChatHeader(currentChat);

        (result.messages || []).forEach(message => {
            addMessage(
                message.content,
                message.role === "user" ? "user" : "assistant",
                message.sources || []
            );
        });

        renderChats();
        switchView("chat");
        scrollMessagesToBottom();

    } catch (error) {
        showToast(error.message);
    }
}


// RENAME CHAT

async function renameChat(chatId, oldTitle) {
    const title = prompt("Enter a new chat name:", oldTitle);

    if (title === null) return;

    if (!title.trim()) {
        showToast("Chat name cannot be empty.");
        return;
    }

    try {
        const result = await apiRequest(
            `/chats/${encodeURIComponent(chatId)}`,
            jsonOptions("PATCH", { title: title.trim() })
        );

        if (currentChat?.id === chatId) {
            currentChat = result.chat;
            updateChatHeader(currentChat);
        }

        await loadChats();
        showToast("Chat renamed successfully.");

    } catch (error) {
        showToast(error.message);
    }
}


// DELETE CHAT

async function removeChat(chatId) {
    if (!confirm("Delete this conversation?")) return;

    try {
        await apiRequest(
            `/chats/${encodeURIComponent(chatId)}`,
            { method: "DELETE" }
        );

        if (currentChat?.id === chatId) {
            currentChat = null;

            localStorage.removeItem(STORAGE_KEYS.activeChat);

            messagesContainer.innerHTML = "";
            welcomeScreen.style.display = "block";
            updateChatHeader(null);
        }

        await loadChats();
        showToast("Conversation deleted.");

    } catch (error) {
        showToast(error.message);
    }
}


// MESSAGE RENDERING

function addMessage(content, type, sources = []) {
    const message = document.createElement("div");
    message.className = `message ${type}`;

    const text = document.createElement("div");
    text.textContent = content;
    message.appendChild(text);

    if (sources.length) {
        const sourceContainer = document.createElement("div");
        sourceContainer.className = "sources";

        const heading = document.createElement("strong");
        heading.textContent = "Sources";
        sourceContainer.appendChild(heading);

        sources.forEach(source => {
            const item = document.createElement("div");
            item.textContent =
                `${displayFilename(source.filename)} — Chunk ${source.chunk_index}`;
            sourceContainer.appendChild(item);
        });

        message.appendChild(sourceContainer);
    }

    messagesContainer.appendChild(message);
    scrollMessagesToBottom();

    return message;
}


// SEND CHAT MESSAGE

chatForm.addEventListener("submit", async event => {
    event.preventDefault();

    const question = messageInput.value.trim();

    if (!question || isSending) return;

    if (!currentChat) {
        showToast("Start a chat from the Documents page first.");
        switchView("documents");
        return;
    }

    welcomeScreen.style.display = "none";

    addMessage(question, "user");
    messageInput.value = "";

    isSending = true;
    sendBtn.disabled = true;
    sendBtn.textContent = "Thinking...";

    const loadingMessage = addMessage(
        "Searching this document and generating an answer...",
        "assistant"
    );

    try {
        const result = await apiRequest(
            `/chats/${encodeURIComponent(currentChat.id)}/messages`,
            jsonOptions("POST", {
                question,
                top_k: 5
            })
        );

        loadingMessage.remove();

        addMessage(result.answer, "assistant", result.sources || []);

        await loadChats();

    } catch (error) {
        loadingMessage.remove();
        addMessage(`Error: ${error.message}`, "assistant error");

    } finally {
        isSending = false;
        sendBtn.disabled = false;
        sendBtn.textContent = "Send ↑";
        messageInput.focus();
    }
});


// TEXTAREA AUTO RESIZE

messageInput.addEventListener("input", () => {
    messageInput.style.height = "auto";
    messageInput.style.height =
        `${Math.min(messageInput.scrollHeight, 150)}px`;
});


// INITIALIZE

async function initializeApp() {
    try {
        await apiRequest("/health");
        console.log("KnowledgeBase AI API connected.");

        await loadDocuments();
        await loadChats();

        const savedChatId = localStorage.getItem(
            STORAGE_KEYS.activeChat
        );

        const savedChatExists = chats.some(
            chat => chat.id === savedChatId
        );

        if (savedChatExists) {
            await openChat(savedChatId);

        } else if (chats.length) {
            await openChat(chats[0].id);

        } else {
            currentChat = null;
            localStorage.removeItem(STORAGE_KEYS.activeChat);
            updateChatHeader(null);
        }

        const savedView = localStorage.getItem(
            STORAGE_KEYS.activeView
        );

        switchView(
            savedView === "documents" ? "documents" : "chat"
        );

    } catch (error) {
        console.error("Initialization failed:", error);
        showToast("Cannot connect to the backend.");
    }
}

initializeApp();





