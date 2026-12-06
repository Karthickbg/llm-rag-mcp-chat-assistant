# RAG Chat Assistant

A tenant-scoped retrieval-augmented generation (RAG) service with a FastAPI backend and a React chat client. Upload a knowledge base, process it into searchable chunks, and ask questions answered from the retrieved content.

![RAG chat client showing grounded answers and source citations](./Screenshot%202026-12-06%20215839.png)

## Project layout

- `main.py` — FastAPI application and knowledge/chat endpoints.
- `services/` — SQLite persistence, document chunking, Ollama embeddings, and ChromaDB vector search.
- `helpers/` — chat history question-rewriting helper.
- `chat-ui/rag-client/` — React, TypeScript, and Vite frontend.
- `chat-ui/rag-client/public/knowledgeBase.json` — bundled sample knowledge base.
- `tests/evaluation_retrieval.py` — retrieval quality evaluation script and dataset.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/) for Python dependencies
- Node.js and npm
- [Ollama](https://ollama.com/) running locally, with the models used by this project:

```powershell
ollama pull nomic-embed-text
ollama pull qwen3.5:4b
```

The embedding model is used when processing/searching knowledge. The chat model generates grounded answers.

## Run locally

From the repository root, install Python dependencies and start the API:

```powershell
uv sync
uv run uvicorn main:app --reload
```

The API listens at `http://localhost:8000`; interactive API documentation is available at `http://localhost:8000/docs`.

In another terminal, install frontend dependencies and start Vite:

```powershell
cd chat-ui/rag-client
npm ci
npm run dev
```

Open the frontend at `http://localhost:5173`. The client defaults to the API at `http://localhost:8000`. To use a different backend URL, set `VITE_API_URL` in the frontend environment before starting/building the client. The backend's development CORS configuration currently allows `localhost:5173` and `127.0.0.1:5173`.

## Use the application

1. Enter a tenant ID in the sidebar.
2. Load the bundled sample knowledge or select a JSON knowledge file and choose **Upload & process**.
3. Processing saves the documents, splits their content into overlapping chunks, creates embeddings, and indexes them for that tenant.
4. Ask a question in the chat. The response includes source documents when the model cites retrieved knowledge.

The sample JSON can also be viewed or downloaded from the sidebar. A knowledge file may be either a `documents` array or an object containing a `documents` array. Each document uses this schema:

```json
{
  "external_id": "refund-policy",
  "type": "policy",
  "title": "Refund Policy",
  "content": "Refunds are processed within five business days.",
  "category": "Payments",
  "tags": ["refund"],
  "language": "en",
  "updated_at": "2026-12-01T10:00:00Z"
}
```

Supported `type` values are `faq`, `policy`, and `article`. `external_id`, `title`, `content`, and a parseable `updated_at` are required by the API. A top-level upload object contains `schema_version`, `tenant_id`, and a non-empty `documents` array; the UI adds the selected tenant ID during upload.

## API overview

- `GET /` — health check.
- `GET /knowledge/get/{tenant_id}` — list a tenant's source documents.
- `POST /knowledge/upload` — create or update source documents for a tenant.
- `POST /knowledge/process/{tenant_id}` — chunk documents, embed them, and update the vector index.
- `GET /knowledge/chunks/{tenant_id}` — list processed chunks.
- `POST /knowledge/search/{tenant_id}` — search indexed chunks (`question`, optional `limit` from 1 to 10).
- `POST /chat` — chat using `{ "tenant_id": "...", "message": "...", "conversation_id": null }`; reuse the returned `conversation_id` to continue a conversation.

## Storage and evaluation

The backend creates `knowledge.db` for source documents, chunks, and conversation messages, and `chroma_db/` for the persistent vector index. These are local runtime data, not source files. Run the server from the repository root so these relative storage paths resolve consistently.

Run the retrieval evaluation from the repository root:

```powershell
uv run python tests/evaluation_retrieval.py
```

It reads `tests/evaluation-dataset.json` and reports Recall@3, Precision@3, MRR, and hit rate. The evaluation requires its tenant's test knowledge to have already been loaded and processed.

Frontend checks:

```powershell
cd chat-ui/rag-client
npm run lint
npm run build
```
