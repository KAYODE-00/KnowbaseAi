
const API_URL = "http://127.0.0.1:8000";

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

let documents = [];
let isSending = false;


// TOAST NOTIFICATIONS

function showToast(message) {
    toast.textContent = message;
    toast.classList.add("show");

    setTimeout(() => {
        toast.classList.remove("show");
    }, 3000);
}


// API REQUEST HELPER

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(`${API_URL}${endpoint}`, options);

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
    }

    return data;
}


// API CONNECTION CHECK

async function checkConnection() {
    try {
        await apiRequest("/health");
        console.log("KnowledgeBase AI API connected.");
    } catch (error) {
        console.error("API connection failed:", error);
        showToast("Cannot connect to the backend.");
    }
}


// NAVIGATION

function switchView(view) {
    const isChat = view === "chat";

    chatView.classList.toggle("active", isChat);
    documentsView.classList.toggle("active", !isChat);

    document.getElementById("pageTitle").textContent =
        isChat ? "AI Assistant" : "Documents";

    document.getElementById("currentView").textContent =
        isChat ? "AI Assistant" : "Documents";

    document.querySelectorAll(".nav-item").forEach(button => {
        button.classList.toggle(
            "active",
            button.dataset.view === view
        );
    });

    if (!isChat) {
        loadDocuments();
    }
}


document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => {
        switchView(button.dataset.view);
    });
});

document.getElementById("newChatBtn").addEventListener("click", () => {
    messagesContainer.innerHTML = "";
    welcomeScreen.style.display = "block";
    messageInput.value = "";
    switchView("chat");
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

    if (documents.length === 0) {
        documentList.innerHTML = `
            <div class="empty-documents">
                <div>▤</div>
                <h3>No documents yet</h3>
                <p>Upload PDF, DOCX, TXT or Markdown files to get started.</p>
            </div>
        `;

        sidebarDocuments.innerHTML = `
            <p class="empty-sidebar">No documents uploaded yet.</p>
        `;

        return;
    }

    documentList.innerHTML = documents.map(document => `
        <div class="document-row">
            <div class="file-icon">▤</div>

            <div class="document-info">
                <strong>${escapeHTML(document.filename)}</strong>
                <span>${document.chunks} text chunks indexed</span>
            </div>

            <button
                class="delete-btn"
                data-filename="${encodeURIComponent(document.filename)}"
            >
                Delete
            </button>
        </div>
    `).join("");

    sidebarDocuments.innerHTML = documents.map(document => `
        <div class="sidebar-document">
            <span>▤</span>
            <span>${escapeHTML(document.filename)}</span>
        </div>
    `).join("");
}


// DELETE DOCUMENT

documentList.addEventListener("click", async event => {
    const button = event.target.closest(".delete-btn");

    if (!button) return;

    const filename = decodeURIComponent(button.dataset.filename);

    if (!confirm(`Delete ${filename}?`)) return;

    try {
        await apiRequest(
            `/documents/${encodeURIComponent(filename)}`,
            { method: "DELETE" }
        );

        showToast("Document deleted successfully.");

        await loadDocuments();

    } catch (error) {
        showToast(error.message);
    }
});


// ESCAPE HTML

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        };

        return entities[character];
    });
}


// CHAT MESSAGE RENDERING

function addMessage(content, type, sources = []) {
    const message = document.createElement("div");

    message.className = `message ${type}`;
    message.textContent = content;

    if (sources.length > 0) {
        const sourceContainer = document.createElement("div");
        sourceContainer.className = "sources";

        const heading = document.createElement("strong");
        heading.textContent = "Sources";

        sourceContainer.appendChild(heading);

        sources.forEach(source => {
            const item = document.createElement("div");

            item.textContent =
                `${source.filename} — Chunk ${source.chunk_index}`;

            sourceContainer.appendChild(item);
        });

        message.appendChild(sourceContainer);
    }

    messagesContainer.appendChild(message);

    messagesContainer.scrollTop = messagesContainer.scrollHeight;

    return message;
}


// ASK KNOWLEDGEBASE AI

chatForm.addEventListener("submit", async event => {
    event.preventDefault();

    const question = messageInput.value.trim();

    if (!question || isSending) return;

    welcomeScreen.style.display = "none";

    addMessage(question, "user");

    messageInput.value = "";

    isSending = true;
    sendBtn.disabled = true;
    sendBtn.textContent = "Thinking...";

    const loadingMessage = addMessage(
        "Searching your documents and generating an answer...",
        "assistant"
    );

    try {
        const result = await apiRequest("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question,
                top_k: 5
            })
        });

        loadingMessage.remove();

        addMessage(
            result.answer,
            "assistant",
            result.sources || []
        );

    } catch (error) {
        loadingMessage.remove();

        addMessage(
            `Error: ${error.message}`,
            "assistant error"
        );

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


// INITIALIZE APPLICATION

async function initializeApp() {
    await checkConnection();
    await loadDocuments();
}

initializeApp();
