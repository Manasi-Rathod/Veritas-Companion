from dataclasses import dataclass
from pathlib import Path
import re


@dataclass
class Chunk:
    id: str
    source: str
    title: str
    text: str


def split_markdown_sections(path: Path) -> list[Chunk]:
    text = path.read_text(encoding="utf-8")
    sections = re.split(r"\n(?=##\s+)", text)
    chunks: list[Chunk] = []

    for index, section in enumerate(sections, start=1):
        title_match = re.search(r"^##\s+(.+)$", section, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else path.stem
        chunks.append(
            Chunk(
                id=f"{path.stem}-{index:03d}",
                source=str(path),
                title=title,
                text=section.strip(),
            )
        )

    return chunks


def load_grounding_documents(directory: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(directory.glob("*.md")):
        chunks.extend(split_markdown_sections(path))
    return chunks
