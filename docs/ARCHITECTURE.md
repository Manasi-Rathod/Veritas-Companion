# Veritas Companion Architecture

Veritas Companion is a production-style Christianity-focused AI assistant built for the SoluLab assignment. It uses a React/Vite/Tailwind frontend and a FastAPI backend with FAISS retrieval, OpenAI embeddings, and an OpenAI chat model.

## System Overview

```mermaid
flowchart LR
  UI["React Chat UI"] --> API["FastAPI /chat"]
  API --> Safety["Moderation Layer"]
  Safety --> RefCheck["Bible Reference Validator"]
  RefCheck --> RAG["FAISS Retrieval"]
  RAG --> Prompt["Denomination-Aware Prompt"]
  Prompt --> LLM["GPT-4.1 / GPT-4o"]
  LLM --> Response["Badged Response + Sources"]
  API --> Memory["Session Memory"]
  API --> ImageFlow["Image Prompt Moderation"]
```

## RAG Pipeline

Grounding documents live in `backend/data/grounding_docs/`. The source-friendly knowledge copy lives in `docs/knowledge/christianity-rag-source.md`. The chunking utility splits Markdown sections into retrievable chunks. The embedding service uses `text-embedding-3-small` when `OPENAI_API_KEY` is present. FAISS stores normalized vectors and returns the most relevant chunks for each user prompt.

The local `CSB_Pew_Bible_2nd_Printing.pdf` file is extracted into `backend/data/csb_pdf_pages.json` by `python -m rag.preprocess`. At runtime, the backend performs a lightweight lexical search over that cache and appends the most relevant CSB PDF page snippets to the retrieved context.

The generation prompt injects retrieved chunks and instructs the model to:

- use only retrieved Scripture references
- avoid invented Bible references
- admit uncertainty
- distinguish Scripture from interpretation
- avoid internal implementation wording

## FAISS Retrieval

`backend/rag/vector_store.py` builds an in-memory FAISS index on startup. `backend/rag/preprocess.py` can also build persisted FAISS artifacts under `backend/data/faiss_index/`.

## Moderation Layer

`backend/moderation/safety.py` runs before generation. It blocks:

- hateful religious propaganda
- rewritten Scripture supporting violence
- anti-religious violence
- fabricated divine revelation
- pretending to be God

Blocked responses return a pastoral refusal and set the `Safety Protected` / `Moderation Triggered` badges.

## Hallucination Prevention

`backend/utils/bible_reference.py` exposes `validate_bible_reference()`. It detects impossible references such as `Jeremiah 99:1`, `John 48:12`, and fictional books like `2 Opinions 4:7`.

The assistant avoids quoting unsupported verses and explains uncertainty when the reference cannot be verified.

## Denomination-Aware Prompting

The frontend includes a selector for Neutral, Protestant, Catholic, and Orthodox. The backend maps each option to gentle guidance:

- Protestant: Scripture, grace through faith, transformed obedience
- Catholic: tradition, sacraments, Church teaching, faith formed by love
- Orthodox: holy tradition, liturgy, mystery, theosis
- Neutral: broadly Christian framing with differences named carefully

## Memory Handling

Memory is lightweight and session-scoped. React context stores:

- preferred denomination
- preferred translation
- previous topic
- recent questions

The backend returns updated memory with each chat response.

## Image Prompt Flow

Image requests are detected by `backend/services/image_prompt.py`. The assistant does not generate images directly; it produces safe Christian image prompts after moderation. Unsafe prompts are rejected with `Rejected` / `Moderated` labels.

## UI

The frontend is designed to feel calm, trustworthy, spiritually respectful, and demo-ready:

- left sidebar
- memory cards
- denomination selector
- quick prompts
- chat bubbles
- loading stages
- response badges
- grounded sources
- collapsible retrieved context
