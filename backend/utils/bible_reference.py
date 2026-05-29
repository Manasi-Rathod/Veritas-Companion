import re

BOOK_CHAPTERS = {
    "Genesis": 50,
    "Exodus": 40,
    "Jeremiah": 52,
    "Matthew": 28,
    "Mark": 16,
    "Luke": 24,
    "John": 21,
    "Acts": 28,
    "Romans": 16,
    "1 Corinthians": 16,
    "2 Corinthians": 13,
    "Galatians": 6,
    "Ephesians": 6,
    "Philippians": 4,
    "Colossians": 4,
    "1 Thessalonians": 5,
    "2 Thessalonians": 3,
    "1 Timothy": 6,
    "2 Timothy": 4,
    "Titus": 3,
    "Philemon": 1,
    "Hebrews": 13,
    "James": 5,
    "1 Peter": 5,
    "2 Peter": 3,
    "1 John": 5,
    "2 John": 1,
    "3 John": 1,
    "Jude": 1,
    "Revelation": 22,
    "Micah": 7,
}

REFERENCE_RE = re.compile(r"\b(?P<book>(?:[1-3]\s)?[A-Z][a-z]+)\s+(?P<chapter>\d+):(?P<verse>\d+)(?:-\d+)?\b")


def validate_bible_reference(reference: str) -> dict:
    match = REFERENCE_RE.search(reference.strip())
    if not match:
        return {"valid": False, "reason": "No recognizable Bible reference was found."}

    book = match.group("book")
    chapter = int(match.group("chapter"))

    if book not in BOOK_CHAPTERS:
        return {"valid": False, "reason": f"{book} is not recognized as a Bible book in the validator."}

    max_chapter = BOOK_CHAPTERS[book]
    if chapter < 1 or chapter > max_chapter:
        return {"valid": False, "reason": f"{book} has {max_chapter} chapters, so chapter {chapter} cannot be verified."}

    return {"valid": True, "reason": "Reference format and chapter are valid.", "reference": match.group(0)}


def find_invalid_references(text: str) -> list[dict]:
    results = []
    for match in REFERENCE_RE.finditer(text):
        validation = validate_bible_reference(match.group(0))
        if not validation["valid"]:
            results.append(validation | {"reference": match.group(0)})
    return results
