KnowledgeBase AI is a document-based question-answering application built with Retrieval-Augmented Generation (RAG). It allows users to upload documents, create separate conversations for their documents, and ask questions using information retrieved from the uploaded content.

The application retrieves relevant sections from a document and passes them to a language model to generate answers grounded in the available context.

## Features

### Document management

- Upload PDF, DOCX, TXT and Markdown files.
- Preview uploaded documents.
- View uploaded documents.
- Delete documents.
- Enforce a configurable upload size limit.

### Document-based conversations

- Create separate conversations for uploaded documents.
- Keep conversations isolated by document.
- Ask questions about document content.
- View previous messages in a conversation.
- Rename conversations.
- Delete conversations.
- Preserve conversation history using SQLite.

### Retrieval-Augmented Generation

- Extract text from supported document formats.
- Split extracted text into smaller chunks.
- Generate vector embeddings using Sentence Transformers.
- Store document embeddings in ChromaDB.
- Retrieve relevant document sections for each question.
- Generate contextual answers using the Groq API.
- Return source information alongside generated answers.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| API framework | FastAPI |
| Frontend | HTML, CSS and JavaScript |
| Language model | Groq |
| Default LLM | Llama 3.3 70B Versatile |
| Embedding model | all-MiniLM-L6-v2 |
| Vector database | ChromaDB |
| Relational database | SQLite |
| PDF processing | PyMuPDF |
| Word document processing | python-docx |
| Testing | pytest and HTTPX |
| Deployment | Pxxl |

## Architecture

KnowledgeBase AI uses a modular backend architecture.

### 1. Document ingestion

When a user uploads a document, the backend validates the file, extracts its contents and prepares the extracted text for processing.

### 2. Text chunking

The extracted text is divided into smaller sections to make retrieval more effective.

The default configuration uses:

- Chunk size: 800 characters
- Chunk overlap: 150 characters

Both values can be changed through environment variables.

### 3. Embedding generation

The Sentence Transformers model converts each text chunk into a numerical vector representation.

The default embedding model is `all-MiniLM-L6-v2`.

### 4. Vector storage

ChromaDB stores the generated embeddings and associated document information.

This allows the application to retrieve relevant sections when a user asks a question.

### 5. Retrieval

When a question is submitted, the retriever searches the stored document chunks for relevant context.

The retrieval process uses the document information to keep conversations associated with the correct uploaded document.

### 6. Answer generation

The retrieved context and user's question are passed to the Groq language model.

The model generates an answer using the retrieved information.

### 7. Conversation storage

SQLite stores conversation records and messages, including their associated source information.

## Project Structure

```text
KnowbaseAi/
│
├── backend/
│   ├── config.py
│   ├── database.py
│   ├── loader.py
│   ├── chunker.py
│   ├── embeddings.py
│   ├── ingestion.py
│   ├── vector_store.py
│   ├── retriever.py
│   ├── generator.py
│   ├── rag_pipeline.py
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── tests/
│   ├── test_api.py
│   ├── test_chunker.py
│   ├── test_embeddings.py
│   ├── test_generator.py
│   ├── test_loader.py
│   ├── test_rag_pipeline.py
│   ├── test_retriever.py
│   └── test_vector_store.py
│
├── uploads/
├── chroma_db/
├── .venv/
├── .env.example
├── .gitignore
└── README.md
```

## Requirements

Before running the application, make sure you have:

- Python 3.11 or later
- pip
- A Groq API key

## Local Installation

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd KnowbaseAi
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r backend/requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root.

Use the following configuration:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

EMBEDDING_MODEL=all-MiniLM-L6-v2

CHUNK_SIZE=800
CHUNK_OVERLAP=150

MAX_UPLOAD_SIZE_MB=20

CORS_ORIGINS=http://127.0.0.1:5500,http://localhost:5500

STORAGE_DIR=.
CHROMA_DB_PATH=./chroma_db
```

Replace `your_groq_api_key` with your actual Groq API key.

Never commit your `.env` file or expose your API key in frontend code.

### 6. Start the backend

Run the following command from the project root:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

### 7. Open the API documentation

FastAPI provides interactive API documentation.

```text
http://127.0.0.1:8000/docs
```

### 8. Start the frontend

Open another PowerShell terminal from the project root.

Run:

```powershell
python -m http.server 5500 --directory frontend
```

Open the application at:

```text
http://127.0.0.1:5500
```

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| GROQ_API_KEY | Groq API authentication key | Required |
| GROQ_MODEL | Language model used for generation | llama-3.3-70b-versatile |
| EMBEDDING_MODEL | Sentence Transformers model | all-MiniLM-L6-v2 |
| CHUNK_SIZE | Maximum chunk size | 800 |
| CHUNK_OVERLAP | Overlap between chunks | 150 |
| MAX_UPLOAD_SIZE_MB | Maximum upload size in MB | 20 |
| CORS_ORIGINS | Allowed frontend origins | Localhost origins |
| STORAGE_DIR | Root directory for persistent application data | Project root |
| CHROMA_DB_PATH | ChromaDB storage directory | ./chroma_db |

## API Endpoints

The backend exposes the following main routes:

| Endpoint | Purpose |
|---|---|
| `/health` | Check backend availability |
| `/documents/upload` | Upload and process a document |
| `/documents` | Retrieve uploaded documents |
| `/documents/{filename}/preview` | Preview document content |
| `/documents/{filename}` | Delete a document |
| `/chats` | Create and list conversations |
| `/chats/{chat_id}` | Retrieve, rename or delete a conversation |
| `/chats/{chat_id}/messages` | Submit a message to a conversation |

The interactive FastAPI documentation at `/docs` provides the available HTTP methods, parameters and response schemas.

## Testing

The project includes automated tests covering the main backend components.

Run the complete test suite:

```bash
python -m pytest -v
```

The current test suite contains 80 tests across eight test modules.

Coverage includes:

- API endpoints
- Document loading
- Text chunking
- Embedding generation
- Vector storage
- Document retrieval
- Answer generation
- RAG pipeline execution

Tests use isolated or mocked resources to avoid modifying the application's actual document storage and database.

## Data Storage

The application uses three main storage locations.

### SQLite

Stores conversation records and message history.

### ChromaDB

Stores document embeddings and associated metadata for semantic retrieval.

### Upload directory

Stores uploaded documents.

For local development, these directories are maintained inside the project storage location.

For production, configure a persistent storage location so uploaded files, conversations and vector data survive application restarts and redeployments.

## Deployment

KnowledgeBase AI is designed to run as a Python FastAPI service.

For Pxxl deployment:

1. Push the project to GitHub.
2. Connect the repository to Pxxl.
3. Select Python as the runtime and FastAPI as the framework.
4. Configure the application start command:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

5. Add the required environment variables through the deployment dashboard.
6. Set `STORAGE_DIR=/data`.
7. Attach a persistent volume mounted at `/data`.
8. Configure `CORS_ORIGINS` with the deployed frontend origin.
9. Deploy and verify the `/health` endpoint.

The production storage directory should contain:

```text
/data/
├── knowledgebase.db
├── uploads/
└── chroma_db/
```

Do not store production data only inside the temporary application filesystem.

## Security Considerations

- API credentials are stored in environment variables.
- The Groq API key is not exposed to the frontend.
- Uploads are restricted to supported document formats.
- Upload size is configurable.
- CORS origins are configurable.
- Uploaded filenames are handled using generated storage names.
- Database queries use parameterized SQL statements.

## Current Project Status

The backend implementation and core RAG functionality have been developed and tested.

The current automated test suite passes all 80 tests.

The next stage is production deployment, persistent storage verification and testing the complete application through its deployed frontend and backend.

## License
MIT