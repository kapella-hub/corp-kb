#!/usr/bin/env python3
"""
FastAPI search endpoint for corporate knowledge base.
"""
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import chromadb
from sentence_transformers import SentenceTransformer

# Config
CHROMA_PATH = "./chroma_db"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Initialize
app = FastAPI(title="Corporate Knowledge Base API")
model = SentenceTransformer(EMBEDDING_MODEL)
client = chromadb.PersistentClient(path=CHROMA_PATH)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SearchResult(BaseModel):
    text: str
    source: str
    score: float
    metadata: dict

class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
    total: int

@app.get("/")
def root():
    return {"status": "ok", "service": "Corporate Knowledge Base API"}

@app.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., description="Search query"),
    top_k: int = Query(5, ge=1, le=20, description="Number of results"),
    source_filter: Optional[str] = Query(None, description="Filter by source file")
):
    """
    Semantic search over corporate knowledge base.
    
    - **q**: Search query
    - **top_k**: Number of results to return (1-20)
    - **source_filter**: Optional filter by source filename
    """
    try:
        collection = client.get_collection("corp_kb")
    except:
        return SearchResponse(query=q, results=[], total=0)
    
    # Embed query
    query_embedding = model.encode([q])[0].tolist()
    
    # Build where filter if needed
    where = {"source": source_filter} if source_filter else None
    
    # Query ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=where
    )
    
    # Format response
    search_results = []
    if results["documents"] and results["documents"][0]:
        for i, doc in enumerate(results["documents"][0]):
            search_results.append(SearchResult(
                text=doc,
                source=results["metadatas"][0][i].get("source", "unknown"),
                score=1.0 - results["distances"][0][i],  # Convert distance to similarity
                metadata=results["metadatas"][0][i]
            ))
    
    return SearchResponse(
        query=q,
        results=search_results,
        total=len(search_results)
    )

@app.get("/stats")
def stats():
    """Get collection statistics."""
    try:
        collection = client.get_collection("corp_kb")
        return {
            "total_documents": collection.count(),
            "collection_name": "corp_kb"
        }
    except:
        return {"total_documents": 0, "collection_name": "corp_kb", "status": "empty"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
