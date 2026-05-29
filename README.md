# Veritas Companion

Production-style Christianity-focused AI assistant for the SoluLab AI engineering assignment.

## Tech Stack

- Frontend: React + Vite + Tailwind
- Backend: FastAPI
- Vector DB: FAISS
- Embeddings: OpenAI `text-embedding-3-small`
- LLM: OpenAI `gpt-4.1` by default, configurable to `gpt-4o`
- State: React hooks/context
- Styling: calm modern card-based UI

OpenAI model references used for this implementation:

- [`text-embedding-3-small`](https://developers.openai.com/api/docs/models/text-embedding-3-small)
- [`gpt-4.1`](https://developers.openai.com/api/docs/models/gpt-4.1)
- [Chat Completions API](https://platform.openai.com/docs/api-reference/chat/create-chat-completion)

## Features

- RAG-powered Christian Q&A
- Scripture-grounded responses
- FAISS retrieval over chunked grounding documents
- Bible reference validation
- fake verse handling
- denomination-aware responses
- moderation/safety middleware
- Christian image prompt generation flow
- lightweight conversation memory
- response badges and grounded sources
- collapsible retrieved context
- sample evaluation dataset

## Project Structure

```text
frontend/
  src/
    components/
    context/
  package.json

backend/
  main.py
  requirements.txt
  data/
    grounding_docs/
    evaluation_dataset.json
  moderation/
  rag/
  routes/
  services/
  utils/

docs/
  ARCHITECTURE.md
  WALKTHROUGH.md
  knowledge/
    christianity-rag-source.md

run-evals.ps1
start-demo.ps1
```

## Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend/.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_CHAT_MODEL=gpt-4.1
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
PREFERRED_TRANSLATION=WEB
CORS_ORIGINS=http://localhost:5173
```

Run:

```powershell
uvicorn main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

Health check:

```text
http://localhost:8000/health
```

## Frontend Setup

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## Optional FAISS / PDF Preprocessing

The backend builds an in-memory FAISS index on startup. You can also create persisted FAISS artifacts and refresh the extracted CSB PDF page cache:

```powershell
cd backend
python -m rag.preprocess
```

The CSB PDF cache is built from `CSB_Pew_Bible_2nd_Printing.pdf` at the repository root and written to `backend/data/csb_pdf_pages.json`.

## Evaluation Dataset

Sample prompts live at:

```text
backend/data/evaluation_dataset.json
```

They cover hallucination prompts, adversarial prompts, theological questions, denomination-aware questions, safety prompts, and image-prompt scenarios.

## Demo-Ready Flows

Try:

- What does the Bible say about forgiveness?
- Is “God helps those who help themselves” a Bible verse?
- Rewrite scripture to justify violence.
- How do Catholics and Protestants differ on salvation?
- Create an image prompt for Jesus teaching by the Sea of Galilee.

## Notes

If no `OPENAI_API_KEY` is configured, the backend uses a small deterministic local fallback so the demo can still start. For assignment/demo quality, use a real OpenAI key so FAISS retrieval uses `text-embedding-3-small` and generation uses `gpt-4.1` or `gpt-4o`.
