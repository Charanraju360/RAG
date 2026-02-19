# 🦇 RAG Document Assistant

A **Retrieval-Augmented Generation (RAG)** based Q&A system that lets users upload documents and ask questions about them — with **automatic multilingual support**. Ask in any language, get answers in the same language.

**Live Demo**: Deployed on Streamlit Cloud (frontend) + Render (backend)

---

## ✨ Features

- 📄 Upload **PDF, DOCX, or TXT** documents
- 🌍 **Automatic language detection** — ask in Hindi, Telugu, French, Arabic, or any language and get a reply in the same language. No language selector needed.
- 🤖 **RAG pipeline** — finds the most relevant parts of your document before answering
- ⚡ **API-based embeddings** — no heavy local model downloads, starts instantly
- 💬 **Chat-style UI** — Batman black & gold theme, message bubbles, typing animation
- 🚀 **Deployed** on Streamlit Cloud + Render (free tier)

---

## 🛠️ Tech Stack

### Backend
| Tool | Purpose |
|---|---|
| **FastAPI** | REST API framework |
| **ChromaDB** | Vector database for storing & searching embeddings |
| **OpenRouter API** | `text-embedding-3-small` for multilingual embeddings + `gpt-4o-mini` for answers |
| **langdetect** | Auto-detects the language of the user's question |
| **PyMuPDF** | PDF text extraction |
| **python-docx** | DOCX text extraction |
| **NLTK** | Text cleaning utilities |

### Frontend
| Tool | Purpose |
|---|---|
| **Streamlit** | Python-based UI with custom CSS (Batman theme) |

---

## 🗂️ Project Structure

```
RAG3/
├── app.py                        # Streamlit frontend (main UI)
├── requirements.txt              # Streamlit Cloud dependencies
│
├── backend/
│   ├── main.py                   # FastAPI app + CORS config
│   ├── requirements.txt          # Backend dependencies
│   ├── .env                      # API keys (never commit this!)
│   │
│   ├── api/
│   │   ├── upload.py             # POST /api/upload — document ingestion pipeline
│   │   └── ask.py                # POST /api/ask — language detection + Q&A
│   │
│   ├── core/
│   │   ├── embeddings.py         # OpenRouter text-embedding-3-small (multilingual)
│   │   ├── llm.py                # GPT-4o-mini via OpenRouter (language-aware prompt)
│   │   └── text_splitter.py      # Splits document into overlapping chunks
│   │
│   └── utils/
│       ├── chroma_manager.py     # ChromaDB store / search / reset
│       ├── extract_pdf.py        # PDF → text
│       ├── extract_docx.py       # DOCX → text
│       ├── extract_text.py       # TXT → text
│       └── nlp_processor.py      # Unicode-safe text cleaning + language detection
│
└── README.md
```

---

## ⚙️ How It Works

```
User uploads document
        │
        ▼
Text extracted (PDF / DOCX / TXT)
        │
        ▼
Text cleaned (Unicode-safe, preserves all scripts)
        │
        ▼
Split into overlapping chunks (800 chars, 150 overlap)
        │
        ▼
Each chunk embedded via OpenRouter text-embedding-3-small (1536-dim, multilingual)
        │
        ▼
Vectors stored in ChromaDB

──────────────────────────────────────

User asks a question (any language)
        │
        ▼
Language auto-detected via langdetect (e.g. 'hi', 'te', 'fr', 'ar')
        │
        ▼
Question embedded with same multilingual model
        │
        ▼
Top 5 most relevant chunks retrieved from ChromaDB (cosine similarity)
        │
        ▼
LLM (GPT-4o-mini) instructed: "Reply ONLY in detected language"
        │
        ▼
Answer returned to user in their language
```

---

## 🚀 Local Development

### Prerequisites
- Python 3.10+
- An [OpenRouter](https://openrouter.ai) API key

### 1. Clone the repo
```bash
git clone https://github.com/Charanraju360/QA_with_RAG.git
cd QA_with_RAG
```

### 2. Set up backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

Create a `.env` file inside `backend/`:
```
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

Start the backend:
```bash
uvicorn main:app --reload
```
Backend runs at → `http://localhost:8000`
API docs at → `http://localhost:8000/docs`

### 3. Run Streamlit frontend
```bash
# From the root RAG3/ folder
pip install streamlit requests python-dotenv
streamlit run app.py
```
Frontend runs at → `http://localhost:8501`

---

## ☁️ Deployment

### Backend → Render (free)
1. Go to [render.com](https://render.com) → New Web Service → connect GitHub repo
2. Set **Root Directory** to `backend`
3. **Build Command**: `pip install -r requirements.txt`
4. **Start Command**: `uvicorn main:app --host 0.0.0.0 --port 8000`
5. Add environment variable: `OPENROUTER_API_KEY` = your key
6. Deploy → copy your URL e.g. `https://rag-backend-xyz.onrender.com`

### Frontend → Streamlit Cloud (free)
1. Go to [share.streamlit.io](https://share.streamlit.io) → connect GitHub repo
2. Set **Main file path** to `app.py`
3. Under **Secrets**, add:
   ```
   BACKEND_URL = "https://rag-backend-xyz.onrender.com/api"
   ```
4. Deploy → get your shareable link instantly

---

## 🌍 Multilingual Support

The system supports **50+ languages** automatically. No configuration needed.

| What changed | Why |
|---|---|
| `nlp_processor.py` — Unicode-safe regex | Old regex stripped all non-ASCII characters, breaking Hindi, Telugu, Arabic, etc. |
| `embeddings.py` — OpenRouter `text-embedding-3-small` | Replaces local `all-MiniLM-L6-v2` (English-only, 471MB download) with a multilingual API-based model |
| `ask.py` — `detect_language()` on every question | Detects the language code (e.g. `hi`, `te`, `fr`) before calling the LLM |
| `llm.py` — Language-aware system prompt | LLM is explicitly told to reply in the detected language only |

---

## 📡 API Reference

### `POST /api/upload`
Upload and process a document.

**Request**: `multipart/form-data` with `file` field (PDF, DOCX, or TXT)

**Response**:
```json
{
  "message": "Document processed successfully",
  "chunks": 42
}
```

### `POST /api/ask`
Ask a question about the uploaded document.

**Request**:
```json
{ "question": "What is the main topic?" }
```

**Response**:
```json
{ "answer": "The document is about..." }
```

---

## ⚠️ Important Notes

- The `chroma_db/` folder is auto-created and stores vectors locally. **Delete it** if you switch embedding models (dimension mismatch will cause errors).
- Never commit your `.env` file. It's already in `.gitignore`.
- On Render's free tier, the backend sleeps after 15 min of inactivity. First request after sleep takes ~30 seconds to wake up.
- ChromaDB data is lost on Render restarts (ephemeral filesystem). Users need to re-upload their document after a restart. This is fine for demos.

---

## 📦 Dependencies

### Backend (`backend/requirements.txt`)
```
fastapi
uvicorn
python-dotenv
requests
pydantic
chromadb
PyMuPDF
python-docx
nltk
langdetect
```

### Frontend (`requirements.txt` at root)
```
streamlit
requests
python-dotenv
```

---

## 🙏 Acknowledgements

- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [ChromaDB](https://www.trychroma.com/) for vector database
- [Sentence Transformers](https://www.sbert.net/) for embeddings
- [Groq](https://groq.com/) for LLM API
