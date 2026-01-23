# AI Advisory RAG Demo (Run Locally)

A small, end-to-end demo that mirrors a typical **AI Advisory** engagement deliverable:

- **UI layer**: React (Vite)
- **API/Service layer**: FastAPI (Python)
- **Vector Search layer**: Qdrant
- **LLM + Embeddings layer**: Ollama (local models)
- **Knowledge layer**: local markdown/text documents

This project demonstrates the **architectural layers** and the **enterprise RAG pattern** (retrieval augmented generation):

```
User → Web UI → API → (Embed) → Vector Search → Retrieved excerpts → LLM → Answer + citations
```

## What this repo is for

- A quick, local demo you can show in onboarding / architecture discussions
- A starting point for an "enterprise-grade" assistant (grounded responses + citations)
- A safe way to learn the moving parts (ingestion, chunking, embeddings, retrieval, prompting)

---

## Prerequisites

- Docker Desktop (or Docker Engine) with `docker compose`
- 8GB+ RAM recommended for local LLMs

---

## Quickstart

### 1) Start the stack

```bash
docker compose up -d --build
```

You should now have:
- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000/health`
- Qdrant: `http://localhost:6333`
- Ollama: `http://localhost:11434`

### 2) Pull local models (Ollama)

On first run, you need a chat model and an embedding model.

```bash
./scripts/pull-models.sh llama3.1 nomic-embed-text
```

If you prefer smaller models, you can swap `llama3.1` for something lighter that exists in Ollama.

### 3) Ingest sample docs

Option A: click **"Ingest sample docs"** in the UI.

Initial screen
![alt text](resources/initial_screen.jpg)

After documents indexing
![alt text](resources/after_indexing.jpg)

Option B: call the API directly:

```bash
curl -X POST http://localhost:8000/ingest
```

### 4) Ask questions
![alt text](resources/asking.jpg)
Example questions:
- "What is the principle of least privilege?"
- "Where should secrets be stored?"
- "How often do we send updates for a Sev1 incident?"
- "Do APIs need versioning?"

---

## Repo structure

```
.
├── backend/                # FastAPI service (ingest + chat)
├── frontend/               # React UI
├── data/docs/              # Knowledge base (markdown/text)
├── scripts/                # Helper scripts (pull models, etc.)
├── docker-compose.yml       # Local stack
└── README.md
```

---

## How it maps to Azure (conceptual)

This demo uses local equivalents for common Azure services:

| Advisory / Azure concept | Azure service (typical) | Local demo equivalent |
|---|---|---|
| Identity / SSO | Entra ID (Azure AD) | *(omitted for simplicity)* |
| Secrets | Key Vault | `.env` / docker secrets (minimal) |
| App runtime | App Service / Functions / AKS | FastAPI container |
| API governance | API Management | *(omitted for simplicity)* |
| Vector search | Azure AI Search (vector) | Qdrant |
| LLM + embeddings | Azure OpenAI | Ollama |
| Knowledge store | Blob / ADLS / SharePoint | Local `data/docs` |
| Monitoring | Azure Monitor + App Insights | Container logs |

---

## API reference

### `GET /health`
Quick config + dependency check.

### `POST /ingest`
Reads `./data/docs` (`.md` and `.txt`), chunks documents, generates embeddings, and upserts them into Qdrant.

### `POST /chat`
Body:

```json
{ "question": "...", "top_k": 5 }
```

Returns:
- `answer`: grounded answer (should only use excerpts)
- `citations`: list of retrieved chunks with score + excerpt

---

## Customize the knowledge base

Add or replace files in `data/docs/` and re-run ingest:

```bash
curl -X POST http://localhost:8000/ingest
```

---

## Troubleshooting

### Ollama models not found
If you see errors like `model not found`, pull the model:

```bash
./scripts/pull-models.sh llama3.1 nomic-embed-text
```

### Qdrant has no index
You must run ingest before chatting:

```bash
curl -X POST http://localhost:8000/ingest
```

---

## Todos
- Replace Ollama with **Azure OpenAI**
- Use **Langchain** for AI plumbing to replace Ollama service call
- Use **Langraph** for backend orchestration
- Replace Qdrant with **Postgres** Vector
- Add **Entra ID / OAuth** simulation (JWT validation) in the API
- Add **security trimming** (per-document ACLs) to mimic enterprise RBAC
- Add **evaluations** (golden questions set) and regression tests
- Add **observability** (OpenTelemetry) + dashboards


---

## License

MIT
