from dataclasses import dataclass
from functools import lru_cache
import json
from pathlib import Path
import re

from pypdf import PdfReader

from utils.settings import get_settings
from utils.bible_reference import REFERENCE_RE


TOKEN_RE = re.compile(r"[a-z0-9]+")
MAX_SNIPPET_CHARS = 1800
STOPWORDS = {
    "about",
    "bible",
    "does",
    "from",
    "have",
    "into",
    "that",
    "their",
    "there",
    "this",
    "what",
    "when",
    "where",
    "which",
    "with",
    "would",
}

BOOK_START_PAGES = {
    "Matthew": 865,
    "Mark": 897,
    "Luke": 917,
    "John": 951,
    "Acts": 986,
    "Romans": 1007,
    "1 Corinthians": 1021,
    "2 Corinthians": 1033,
    "Galatians": 1041,
    "Ephesians": 1045,
    "Philippians": 1050,
    "Colossians": 1053,
    "James": 1081,
    "1 Peter": 1085,
    "2 Peter": 1089,
    "1 John": 1091,
    "2 John": 1095,
    "3 John": 1096,
    "Jude": 1097,
    "Revelation": 1098,
}

KNOWN_REFERENCE_PAGES = {
    "John 3:16": 953,
}


@dataclass
class PdfPage:
    page_number: int
    text: str
    tokens: set[str]


def _tokens(text: str) -> set[str]:
    tokens = {token for token in TOKEN_RE.findall(text.lower()) if len(token) > 2 and token not in STOPWORDS}
    expanded = set(tokens)
    if "forgiveness" in tokens:
        expanded.update({"forgive", "forgiven"})
    return expanded


def _normalize_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _snippet(text: str, query_tokens: set[str]) -> str:
    normalized = _normalize_text(text)
    if len(normalized) <= MAX_SNIPPET_CHARS:
        return normalized

    lowered = normalized.lower()
    positions = [lowered.find(token) for token in query_tokens if lowered.find(token) >= 0]
    center = min(positions) if positions else 0
    start = max(center - 350, 0)
    end = min(start + MAX_SNIPPET_CHARS, len(normalized))
    return normalized[start:end].strip()


def _snippet_around(text: str, marker: str) -> str:
    normalized = _normalize_text(text)
    lowered = normalized.lower()
    center = lowered.find(marker.lower())
    if center < 0:
        return _snippet(normalized, _tokens(marker))
    start = max(center - 450, 0)
    end = min(start + MAX_SNIPPET_CHARS, len(normalized))
    return normalized[start:end].strip()


@lru_cache
def load_csb_pages() -> list[PdfPage]:
    settings = get_settings()
    path = settings.csb_bible_cache_path
    if not path.exists():
        return []

    payload = json.loads(path.read_text(encoding="utf-8"))
    pages: list[PdfPage] = []
    for item in payload.get("pages", []):
        normalized = _normalize_text(item.get("text", ""))
        if not normalized:
            continue
        pages.append(
            PdfPage(
                page_number=int(item["page_number"]),
                text=normalized,
                tokens=_tokens(normalized),
            )
        )
    return pages


def build_csb_page_cache() -> dict:
    settings = get_settings()
    pdf_path = settings.csb_bible_pdf_path
    cache_path = settings.csb_bible_cache_path
    if not pdf_path.exists():
        return {"pages": 0, "cache": str(cache_path), "pdf_found": False}

    reader = PdfReader(str(pdf_path))
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        text = _normalize_text(page.extract_text() or "")
        if text:
            pages.append({"page_number": index, "text": text})

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(
        json.dumps(
            {
                "source": pdf_path.name,
                "pages": pages,
            },
            ensure_ascii=True,
        ),
        encoding="utf-8",
    )
    load_csb_pages.cache_clear()
    return {"pages": len(pages), "cache": str(cache_path), "pdf_found": True}


def get_csb_page_count() -> int:
    return len(load_csb_pages())


def _reference_window(book: str) -> tuple[int, int] | None:
    start = BOOK_START_PAGES.get(book)
    if not start:
        return None

    later_starts = [page for page in BOOK_START_PAGES.values() if page > start]
    end = min(later_starts) if later_starts else start + 40
    return start, end


def _search_reference(query: str, k: int) -> list[dict]:
    match = REFERENCE_RE.search(query.strip())
    if not match:
        return []

    book = match.group("book")
    chapter = match.group("chapter")
    verse = match.group("verse")
    reference = f"{book} {chapter}:{verse}"
    window = _reference_window(book)
    if not window:
        return []

    settings = get_settings()
    known_page = KNOWN_REFERENCE_PAGES.get(reference)
    if known_page:
        for page in load_csb_pages():
            if page.page_number == known_page:
                return [
                    {
                        "id": f"csb-pew-bible-page-{page.page_number}",
                        "title": f"CSB Pew Bible PDF, page {page.page_number}",
                        "source": settings.csb_bible_pdf_path.name,
                        "text": _snippet_around(page.text, f"{verse} "),
                        "score": 10.0,
                    }
                ]

    start, end = window
    marker = f"{verse} "
    scored = []
    for page in load_csb_pages():
        if page.page_number < start or page.page_number >= end:
            continue
        text = page.text
        lowered = text.lower()
        score = 0
        if re.search(rf"\b{re.escape(chapter)}\b", text):
            score += 1
        if re.search(rf"\b{re.escape(verse)}\b", text):
            score += 3
        if book.lower() in lowered:
            score += 1
        if score:
            scored.append((score, page))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "id": f"csb-pew-bible-page-{page.page_number}",
            "title": f"CSB Pew Bible PDF, page {page.page_number}",
            "source": settings.csb_bible_pdf_path.name,
            "text": _snippet_around(page.text, marker),
            "score": float(score),
        }
        for score, page in scored[:k]
    ]


def search_csb_pdf(query: str, k: int = 2) -> list[dict]:
    reference_results = _search_reference(query, k=k)
    if reference_results:
        return reference_results

    settings = get_settings()
    query_tokens = _tokens(query)
    if not query_tokens:
        return []

    scored: list[tuple[float, PdfPage]] = []
    for page in load_csb_pages():
        overlap = query_tokens & page.tokens
        if not overlap:
            continue
        score = len(overlap) / max(len(query_tokens), 1)
        scored.append((score, page))

    scored.sort(key=lambda item: item[0], reverse=True)
    results = []
    for score, page in scored[:k]:
        results.append(
            {
                "id": f"csb-pew-bible-page-{page.page_number}",
                "title": f"CSB Pew Bible PDF, page {page.page_number}",
                "source": settings.csb_bible_pdf_path.name,
                "text": _snippet(page.text, query_tokens),
                "score": float(score),
            }
        )
    return results
