#!/usr/bin/env python3
"""
Ingest documents into ChromaDB with embeddings.
Supports: PDF, DOCX, TXT, Markdown
"""
import os
from pathlib import Path
from typing import List, Dict
import chromadb
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
    Docx2txtLoader,
)

# Config
CHROMA_PATH = "./chroma_db"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 512
CHUNK_OVERLAP = 50

# Initialize
model = SentenceTransformer(EMBEDDING_MODEL)
client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(
    name="corp_kb",
    metadata={"description": "Corporate knowledge base"}
)
splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
)

def load_document(file_path: str) -> List[Dict]:
    """Load a single document and return chunks with metadata."""
    path = Path(file_path)
    ext = path.suffix.lower()
    
    # Choose loader based on file type
    if ext == ".pdf":
        loader = PyPDFLoader(file_path)
    elif ext == ".docx":
        loader = Docx2txtLoader(file_path)
    elif ext == ".md":
        loader = UnstructuredMarkdownLoader(file_path)
    elif ext == ".txt":
        loader = TextLoader(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
    
    docs = loader.load()
    text = "\n\n".join([doc.page_content for doc in docs])
    
    # Split into chunks
    chunks = splitter.split_text(text)
    
    # Metadata
    metadata = {
        "source": path.name,
        "path": str(path.absolute()),
        "type": ext[1:],
    }
    
    return [{"text": chunk, "metadata": metadata} for chunk in chunks]

def ingest_documents(data_dir: str = "./data"):
    """Ingest all documents from a directory."""
    data_path = Path(data_dir)
    
    if not data_path.exists():
        print(f"❌ Data directory not found: {data_dir}")
        return
    
    # Supported extensions
    exts = [".pdf", ".docx", ".md", ".txt"]
    files = [f for f in data_path.rglob("*") if f.suffix.lower() in exts]
    
    if not files:
        print(f"❌ No supported files found in {data_dir}")
        return
    
    print(f"📂 Found {len(files)} documents to ingest")
    
    all_chunks = []
    for file_path in files:
        print(f"📄 Processing: {file_path.name}")
        try:
            chunks = load_document(str(file_path))
            all_chunks.extend(chunks)
        except Exception as e:
            print(f"⚠️  Failed to process {file_path.name}: {e}")
    
    if not all_chunks:
        print("❌ No chunks to ingest")
        return
    
    print(f"🔄 Embedding {len(all_chunks)} chunks...")
    
    # Batch embed
    texts = [c["text"] for c in all_chunks]
    embeddings = model.encode(texts, show_progress_bar=True).tolist()
    
    # Prepare for ChromaDB
    ids = [f"{c['metadata']['source']}_{i}" for i, c in enumerate(all_chunks)]
    metadatas = [c["metadata"] for c in all_chunks]
    
    # Add to collection
    collection.add(
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )
    
    print(f"✅ Ingested {len(all_chunks)} chunks from {len(files)} documents")
    print(f"📊 Collection size: {collection.count()}")

if __name__ == "__main__":
    import sys
    data_dir = sys.argv[1] if len(sys.argv) > 1 else "./data"
    ingest_documents(data_dir)
