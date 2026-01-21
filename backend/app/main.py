import os
import hashlib
from typing import List, Optional

import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.1")
OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "docs")
DOCS_PATH = os.getenv("DOCS_PATH", "/app/data/docs")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

app = FastAPI(title="AI Advisory RAG Demo", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in CORS_ORIGINS if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

qdrant = QdrantClient(url=QDRANT_URL)


# -----------------
# Models
# -----------------
class IngestResponse(BaseModel):
    documents_indexed: int
    chunks_indexed: int


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)
    top_k: int = Field(5, ge=1, le=20)


class Citation(BaseModel):
    source: str
    chunk_id: str
    score: float
    excerpt: str


class ChatResponse(BaseModel):
    answer: str
    citations: List[Citation]


# -----------------
# Utilities
# -----------------
def _sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def ensure_collection(vector_size: int) -> None:
    """Create collection if missing."""
    existing = [c.name for c in qdrant.get_collections().collections]
    if QDRANT_COLLECTION in existing:
        return

    qdrant.create_collection(
        collection_name=QDRANT_COLLECTION,
        vectors_config=qmodels.VectorParams(
            size=vector_size,
            distance=qmodels.Distance.COSINE,
        ),
    )


def ollama_embed(text: str) -> List[float]:
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/embeddings",
        json={"model": OLLAMA_EMBED_MODEL, "prompt": text},
        timeout=60,
    )
    if resp.status_code != 200:
        raise HTTPException(status_code=500, detail=f"Ollama embeddings failed: {resp.text}")
    data = resp.json()
    return data["embedding"]


def ollama_chat(system: str, user: str) -> str:
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": OLLAMA_CHAT_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
        },
        timeout=120,
    )
    if resp.status_code != 200:
        raise HTTPException(status_code=500, detail=f"Ollama chat failed: {resp.text}")
    data = resp.json()
    return data.get("message", {}).get("content", "").strip()


def read_text_files(folder: str) -> List[tuple[str, str]]:
    docs: List[tuple[str, str]] = []
    if not os.path.isdir(folder):
        return docs
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue
        if not (name.endswith(".txt") or name.endswith(".md")):
            continue
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            docs.append((name, f.read()))
    return docs


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 120) -> List[str]:
    """Very simple character-based chunking (good enough for a demo)."""
    text = "\n".join([line.rstrip() for line in text.splitlines()]).strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


def build_system_prompt() -> str:
    return (
        "You are a helpful enterprise knowledge assistant. "
        "Answer ONLY using the provided SOURCE EXCERPTS. "
        "If the answer cannot be found in the excerpts, say you don't know. "
        "Be concise. Include short bullet points when helpful."
    )


def format_user_prompt(question: str, citations: List[Citation]) -> str:
    parts = ["SOURCE EXCERPTS:"]
    for i, c in enumerate(citations, start=1):
        parts.append(f"[{i}] Source: {c.source} (chunk {c.chunk_id}, score {c.score:.3f})\n{c.excerpt}")
    parts.append("\nQUESTION:")
    parts.append(question)
    parts.append(
        "\nINSTRUCTIONS: Use ONLY the SOURCE EXCERPTS. If not enough information, say you don't know."
    )
    return "\n\n".join(parts)


# -----------------
# Routes
# -----------------
@app.get("/health")
def health():
    return {
        "status": "ok",
        "qdrant": QDRANT_URL,
        "collection": QDRANT_COLLECTION,
        "ollama": OLLAMA_BASE_URL,
        "chat_model": OLLAMA_CHAT_MODEL,
        "embed_model": OLLAMA_EMBED_MODEL,
    }


@app.post("/ingest", response_model=IngestResponse)
def ingest():
    docs = read_text_files(DOCS_PATH)
    if not docs:
        raise HTTPException(
            status_code=400,
            detail=f"No .txt/.md files found in {DOCS_PATH}. Add files under ./data/docs and retry.",
        )

    # Determine vector size by embedding a tiny string once
    test_vec = ollama_embed("test")
    ensure_collection(vector_size=len(test_vec))

    total_chunks = 0
    for filename, content in docs:
        chunks = chunk_text(content)
        points = []
        for idx, chunk in enumerate(chunks):
            chunk_id = f"{filename}::{idx}"
            vec = ollama_embed(chunk)
            points.append(
                qmodels.PointStruct(
                    id=_sha1(chunk_id),
                    vector=vec,
                    payload={
                        "source": filename,
                        "chunk_id": chunk_id,
                        "text": chunk,
                    },
                )
            )
        if points:
            qdrant.upsert(collection_name=QDRANT_COLLECTION, points=points)
            total_chunks += len(points)

    return IngestResponse(documents_indexed=len(docs), chunks_indexed=total_chunks)


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    # Ensure collection exists
    existing = [c.name for c in qdrant.get_collections().collections]
    if QDRANT_COLLECTION not in existing:
        raise HTTPException(status_code=400, detail="No index found. Run POST /ingest first.")

    qvec = ollama_embed(question)
    hits = qdrant.search(
        collection_name=QDRANT_COLLECTION,
        query_vector=qvec,
        limit=req.top_k,
        with_payload=True,
    )

    citations: List[Citation] = []
    for h in hits:
        payload = h.payload or {}
        text = (payload.get("text") or "").strip()
        # Keep excerpt short for prompt efficiency
        excerpt = text[:900] + ("…" if len(text) > 900 else "")
        citations.append(
            Citation(
                source=str(payload.get("source", "unknown")),
                chunk_id=str(payload.get("chunk_id", "unknown")),
                score=float(h.score),
                excerpt=excerpt,
            )
        )

    system = build_system_prompt()
    user = format_user_prompt(question, citations)
    answer = ollama_chat(system=system, user=user)

    return ChatResponse(answer=answer, citations=citations)
