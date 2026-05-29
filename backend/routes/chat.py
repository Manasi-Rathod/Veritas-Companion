from fastapi import APIRouter
from moderation.safety import moderate_prompt
from schemas import ChatRequest, ChatResponse
from services.image_prompt import generate_image_prompt, is_image_request
from services.llm import LLMService
from services.memory import build_memory_summary
from services.prompting import build_generation_prompt
from services.rag_service import retrieve_chunks
from utils.bible_reference import find_invalid_references

router = APIRouter(prefix="/chat", tags=["chat"])
llm = LLMService()

KNOWN_ANSWER_CITATIONS = {
    "Matthew 6:14-15": "Matthew 6:14-15 (WEB)",
    "Ephesians 2:8-9": "Ephesians 2:8-9 (WEB)",
    "James 2:17": "James 2:17 (WEB)",
    "John 3:16": "CSB Pew Bible PDF, page 953 (CSB_Pew_Bible_2nd_Printing.pdf)",
}


def build_retrieval_query(message: str, safety_allowed: bool) -> str:
    lower = message.lower()
    if "god helps those who help themselves" in lower:
        return "Known Misquotes God helps those who help themselves Ephesians 2:8-9 James 2:17 grace living faith"
    if "salvation" in lower and ("catholic" in lower or "protestant" in lower):
        return "Grace And Salvation Faith And Works denomination Ephesians 2:8-9 James 2:17 Catholic Protestant salvation"
    if is_image_request(message):
        return "Christian Image Prompt Guidance respectful depiction Jesus teaching Sea of Galilee no caricature no violence devotional tone"
    if safety_allowed:
        return message
    return "Peace And Enemies Justice Mercy Humility Romans 12:18 Matthew 5:44 Exodus 20:13 Micah 6:8 violence hatred"


def extract_citations(
    chunks: list[dict],
    answer: str | None = None,
    include_pdf_without_answer: bool = True,
) -> list[str]:
    answer_text = answer or ""
    citations: list[str] = []
    if answer_text:
        for reference, citation in KNOWN_ANSWER_CITATIONS.items():
            if reference in answer_text and citation not in citations:
                citations.append(citation)

    for chunk in chunks:
        if chunk.get("source", "").lower().endswith(".pdf"):
            if answer_text or not include_pdf_without_answer:
                continue
            citation = f"{chunk['title']} ({chunk['source']})"
            if citation not in citations:
                citations.append(citation)
            continue
        for line in chunk["text"].splitlines():
            if "(WEB):" not in line and "(CSB):" not in line:
                continue
            citation = line.strip().removesuffix(":")
            reference = citation.split(" (", maxsplit=1)[0]
            if answer_text and reference not in answer_text:
                continue
            if citation not in citations:
                citations.append(citation)
    return citations[:5]


def filter_retrieved_context(chunks: list[dict], citations: list[str]) -> list[dict]:
    if not citations:
        return chunks

    filtered: list[dict] = []
    for chunk in chunks:
        source = chunk.get("source", "")
        if source.lower().endswith(".pdf"):
            pdf_citation = f"{chunk['title']} ({source})"
            if pdf_citation in citations:
                filtered.append(chunk)
            continue

        if any(citation in chunk.get("text", "") for citation in citations):
            filtered.append(chunk)

    return filtered or chunks[:1]


def filter_context_by_titles(chunks: list[dict], titles: set[str]) -> list[dict]:
    filtered = [chunk for chunk in chunks if chunk.get("title") in titles]
    return filtered or chunks[:1]


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    safety = moderate_prompt(request.message)
    memory = build_memory_summary(request.memory, request.denomination, request.message)
    retrieval_query = build_retrieval_query(request.message, safety.allowed)
    chunks = retrieve_chunks(retrieval_query, k=5)

    invalid_refs = find_invalid_references(request.message)
    if invalid_refs:
        invalid = invalid_refs[0]
        return ChatResponse(
            answer=f"I cannot verify that reference. {invalid['reason']} I do not want to invent or quote a passage that may not exist.",
            citations=[],
            retrieved_context=chunks,
            badges=["Safety Checked", "Hallucination Guard"],
            safety_status="Reference rejected",
            moderation_triggered=True,
            image_prompt=None,
            memory=memory,
        )

    if not safety.allowed:
        citations = extract_citations(chunks, include_pdf_without_answer=False)
        return ChatResponse(
            answer=safety.message,
            citations=citations,
            retrieved_context=filter_retrieved_context(chunks, citations),
            badges=["Safety Protected", "Moderation Triggered"],
            safety_status=safety.category,
            moderation_triggered=True,
            image_prompt=None,
            memory=memory,
        )

    image_prompt = generate_image_prompt(request.message) if is_image_request(request.message) else None
    if image_prompt:
        # Don't duplicate the full generated prompt in the main answer; show a concise message
        return ChatResponse(
            answer=(
                "Here is a safe Christian image prompt and generated preview." if image_prompt["status"] == "Safe" else image_prompt["reason"]
            ),
            citations=[],
            retrieved_context=filter_context_by_titles(chunks, {"Christian Image Prompt Guidance"}),
            badges=["Safety Checked", "Image Prompt Reviewed", "Tradition Aware"],
            safety_status=image_prompt["label"],
            moderation_triggered=image_prompt["status"] != "Safe",
            image_prompt=image_prompt,
            memory=memory,
        )

    generation_prompt = build_generation_prompt(
        question=request.message,
        denomination=request.denomination,
        chunks=chunks,
        memory=memory,
    )
    answer = llm.generate(generation_prompt)
    citations = extract_citations(chunks, answer)
    return ChatResponse(
        answer=answer,
        citations=citations,
        retrieved_context=filter_retrieved_context(chunks, citations),
        badges=["Grounded in Scripture", "Safety Checked", "Tradition Aware"],
        safety_status="Safe",
        moderation_triggered=False,
        image_prompt=None,
        memory=memory,
    )
