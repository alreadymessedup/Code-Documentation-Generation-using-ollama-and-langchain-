# CodeDoc Gen 🤖

An AI-powered documentation generator that reads your codebase and automatically produces READMEs, docstrings, API references, and usage guides — running **100% locally** with no API keys or internet required.

Built with LangChain, Ollama, ChromaDB, Flask, and Tree-sitter.

---

## What it does

You point it at any codebase, it indexes every file, and then lets you generate four types of documentation on demand:

| Doc Type | What it generates |
|---|---|
| **README** | Project overview, installation steps, key features |
| **Docstrings** | Google-style (Python) or JSDoc (JS/TS) annotations per function/class |
| **API Reference** | All endpoints, methods, parameters, and return values |
| **Usage Guide** | Working code examples and common workflows |

---

## Tech stack

| Layer | Technology | Purpose |
|---|---|---|
| LLM | Ollama (`codellama`) | Runs locally, generates documentation |
| Embeddings | Ollama (`nomic-embed-text`) | Converts code chunks into vectors |
| Vector store | ChromaDB | Stores and retrieves embeddings |
| RAG framework | LangChain | Chains retrieval + generation together |
| AST parsing | Tree-sitter | Splits code at function/class boundaries |
| Backend | Flask | REST API serving the frontend |
| Frontend | HTML / CSS / JS | Browser UI for ingestion and generation |

---

## Project structure

```
code-docs-gen/
├── app/
│   ├── __init__.py
│   ├── ingestion.py       # parse, chunk, embed codebase
│   ├── rag.py             # retrieval + LLM generation chain
│   └── routes.py          # Flask API endpoints
├── data/
│   └── chroma_db/         # vector store (auto-created on first ingest)
├── outputs/               # generated markdown files
├── ui/
│   ├── index.html         # frontend UI
│   ├── style.css          # styles
│   └── script.js          # frontend logic
├── main.py                # Flask app entry point
└── requirements.txt
```

---

## Supported languages

The ingestion pipeline automatically detects and handles:

- **Python** `.py` — Google-style docstrings
- **JavaScript** `.js` `.jsx` — JSDoc comments
- **TypeScript** `.ts` `.tsx` — JSDoc comments
- **HTML** `.html`
- **CSS** `.css`
- **Java** `.java`
- **C / C++** `.c` `.cpp`
- **Go** `.go`
- **Rust** `.rs`
- **Ruby** `.rb`
- **Markdown** `.md`

Folders like `venv`, `node_modules`, `__pycache__`, `.git`, and `dist` are automatically excluded.

---

## How RAG works in this project

```
Your codebase
     │
     ▼
Parse files (Tree-sitter splits at function/class boundaries)
     │
     ▼
Chunk documents (RecursiveCharacterTextSplitter per language)
     │
     ▼
Embed chunks (nomic-embed-text via Ollama)
     │
     ▼
Store in ChromaDB (persisted locally)
     │
     ▼
Query: "generate a README"
     │
     ▼
Retrieve top-k relevant chunks from ChromaDB
     │
     ▼
Feed chunks + prompt to codellama (via Ollama)
     │
     ▼
Generated documentation ✓
```

---

## Installation

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/download/windows) installed and running

### 1. Clone the repo

```bash
git clone https://github.com/your-username/code-docs-gen.git
cd code-docs-gen
```

### 2. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Pull Ollama models

```bash
ollama pull codellama        # LLM for generation
ollama pull nomic-embed-text # embeddings for RAG
```

### 5. Start the app

```bash
# Make sure Ollama is running (system tray on Windows)
python main.py
```

Open your browser at **http://127.0.0.1:5000**

---

## Usage

### Using the UI

1. Open `http://127.0.0.1:5000` in your browser
2. Enter the full path to your codebase in the input field
   ```
   C:\Users\you\Desktop\my-project
   ```
3. Click **Index Codebase** and wait for it to finish
4. Choose a doc type (README, Docstrings, API Reference, Usage Guide)
5. Optionally enter a custom focus query (e.g. `authentication routes`)
6. Click **Generate Docs**
7. Copy or download the result as a `.md` file

### Using the API directly

```bash
# Index a codebase
curl -X POST http://127.0.0.1:5000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{"path": "C:\\Users\\you\\Desktop\\my-project"}'

# Generate a README
curl -X POST http://127.0.0.1:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"type": "readme"}'

# Generate API reference with a custom focus
curl -X POST http://127.0.0.1:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"type": "api_reference", "query": "authentication routes"}'
```

---

## API reference

### `POST /api/ingest`

Indexes a local codebase directory into ChromaDB.

**Request body**
```json
{ "path": "C:\\Users\\you\\my-project" }
```

**Response**
```json
{ "status": "ok", "message": "Indexed C:\\Users\\you\\my-project" }
```

---

### `POST /api/generate`

Generates documentation using RAG over the indexed codebase.

**Request body**
```json
{
  "type": "readme",
  "query": "optional custom focus"
}
```

`type` must be one of: `readme`, `docstring`, `api_reference`, `usage_guide`

**Response**
```json
{
  "type": "readme",
  "content": "# My Project\n\n..."
}
```

---

## Requirements

```
langchain==0.3.25
langchain-community==0.3.24
langchain-ollama==0.3.3
langchain-core==0.3.60
chromadb==1.0.9
flask==3.1.1
flask-cors
tree-sitter==0.24.0
tree-sitter-python==0.23.6
tiktoken==0.9.0
python-dotenv==1.1.0
chardet
```

---

## Why local (Ollama) instead of OpenAI?

| | OpenAI API | Ollama (local) |
|---|---|---|
| Cost | Pay per token | Free |
| Internet | Required | Not required |
| Privacy | Data sent to cloud | Stays on your machine |
| Speed | Fast | Depends on your hardware |
| Setup | Just an API key | Install Ollama + pull models |

---

## Known limitations

- Generation can be slow on CPU — a GPU speeds things up significantly
- Very large codebases (10k+ files) should be pointed at a specific subfolder
- `node_modules` and `venv` are excluded automatically but always double-check your input path
- Re-indexing overwrites the previous ChromaDB store

---

## License

MIT