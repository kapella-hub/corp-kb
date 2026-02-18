# 🔍 Corporate Knowledge Base

Semantic search over corporate documents with embeddings + vector search.

Built for **2-day hackathon MVP** with Python, ChromaDB, FastAPI, and Streamlit.

## Features

- 📄 **Multi-format support**: PDF, DOCX, Markdown, TXT
- 🧠 **Semantic search**: Understands context, not just keywords
- ⚡ **Fast**: Local ChromaDB, no external API calls for search
- 🎨 **Clean UI**: Streamlit interface
- 🔌 **REST API**: FastAPI backend for integrations

## Quick Start

### 1. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Add Documents

Place your documents in the `data/` folder:

```bash
mkdir data
cp /path/to/your/docs/* data/
```

Supported formats: `.pdf`, `.docx`, `.md`, `.txt`

### 3. Ingest Documents

```bash
python ingest.py
```

This will:
- Load all documents from `data/`
- Chunk them into 512-token pieces
- Generate embeddings (Sentence Transformers)
- Store in ChromaDB (`chroma_db/`)

### 4. Start API

```bash
python api.py
```

API runs on `http://localhost:8000`

**Test it:**
```bash
curl "http://localhost:8000/search?q=vacation%20policy&top_k=3"
```

### 5. Launch UI

In a separate terminal:

```bash
streamlit run app.py
```

Opens browser at `http://localhost:8501`

## Project Structure

```
corp-kb/
├── ingest.py          # Document ingestion pipeline
├── api.py             # FastAPI search endpoint
├── app.py             # Streamlit UI
├── requirements.txt   # Python dependencies
├── data/              # Place documents here
├── chroma_db/         # Vector database (auto-created)
└── README.md          # This file
```

## API Reference

### `GET /search`

Search the knowledge base.

**Parameters:**
- `q` (required): Search query
- `top_k` (optional): Number of results (default: 5, max: 20)
- `source_filter` (optional): Filter by source filename

**Example:**
```bash
curl "http://localhost:8000/search?q=what%20is%20our%20vacation%20policy&top_k=5"
```

### `GET /stats`

Get collection statistics.

**Example:**
```bash
curl "http://localhost:8000/stats"
```

## How It Works

1. **Ingestion:**
   - Documents are loaded with LangChain loaders
   - Split into overlapping chunks (512 tokens, 50 overlap)
   - Embedded with Sentence Transformers (`all-MiniLM-L6-v2`)
   - Stored in ChromaDB with metadata

2. **Search:**
   - Query is embedded with the same model
   - ChromaDB finds nearest neighbors (cosine similarity)
   - Results ranked by relevance score

3. **UI:**
   - Streamlit provides search interface
   - Calls FastAPI backend
   - Displays results with relevance scores

## Strands Agent Integration

To use Strands agents for LLM-powered Q&A over retrieved chunks:

1. Install Strands SDK (add to `requirements.txt`)
2. Create `llm_agent.py` to wrap search results + LLM call
3. Add `/ask` endpoint in `api.py` that:
   - Searches knowledge base
   - Passes top chunks to Strands agent
   - Returns generated answer

Example stub:

```python
# llm_agent.py (TODO: Add Strands integration)
from strands import Agent  # or your Strands import

def answer_question(query: str, context_chunks: list) -> str:
    """Use Strands agent to answer question with retrieved context."""
    context = "\n\n".join(context_chunks)
    prompt = f"Context:\n{context}\n\nQuestion: {query}\nAnswer:"
    
    # Call your Strands agent here
    agent = Agent(...)
    response = agent.run(prompt)
    return response
```

## Hackathon Day Plan

### Day 1: Core Pipeline
- ✅ Ingest sample documents
- ✅ Get search working
- ✅ Basic UI

### Day 2: Polish + Demo
- Add more data sources
- Improve UI (highlights, filters)
- Add Strands agent integration for Q&A
- Prepare demo

## Tips

**Chunking:**
- Default: 512 tokens, 50 overlap
- Adjust in `ingest.py` if needed
- Larger chunks = more context, worse precision
- Smaller chunks = better precision, less context

**Performance:**
- Embeddings are cached in ChromaDB
- Re-ingestion overwrites existing chunks
- Use `source_filter` to narrow search scope

**Data Sources:**
- Slack: Export as JSON, convert to Markdown
- Confluence: Export as HTML, convert to Markdown
- GitHub: Clone repos, ingest READMEs and docs

## Troubleshooting

**"Collection not found"**
- Run `python ingest.py` first to create collection

**"API not reachable"**
- Make sure `api.py` is running on port 8000
- Check firewall/port forwarding

**"No results found"**
- Check if documents were ingested: `curl http://localhost:8000/stats`
- Try broader queries

## License

MIT — do whatever you want with it.

---

Built with 🚀 for hackathon demo. Good luck!
