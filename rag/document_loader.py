"""Document loader and chunker for the local Markdown/text knowledge base."""

from pathlib import Path
import re

DEFAULT_KB_DIR = Path(__file__).resolve().parent.parent / "data" / "knowledge_base"


def _split_markdown_sections(text, source_name):
    """Split a Markdown document into heading-based chunks."""
    chunks = []
    doc_title = source_name
    current_heading = ""
    buffer = []

    def flush():
        content = "\n".join(buffer).strip()
        if not content:
            return
        title = f"{doc_title} — {current_heading}" if current_heading else doc_title
        chunks.append({
            "chunk_id": f"{source_name}::{len(chunks)}",
            "source": source_name,
            "title": title,
            "text": content,
        })

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("# "):
            flush()
            buffer = []
            doc_title = line[2:].strip()
            current_heading = ""
        elif re.match(r"^##+\s+", line):
            flush()
            buffer = []
            current_heading = re.sub(r"^##+\s+", "", line).strip()
        else:
            buffer.append(line)

    flush()
    return chunks


def load_knowledge_base(kb_dir=None):
    """
    Load and chunk all .md and .txt files from the knowledge base directory.

    Returns a list of chunk dicts with keys: chunk_id, source, title, text.
    """
    directory = Path(kb_dir) if kb_dir is not None else DEFAULT_KB_DIR
    if not directory.exists() or not directory.is_dir():
        return []

    chunks = []
    for path in sorted(directory.iterdir()):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        chunks.extend(_split_markdown_sections(text, path.name))

    return chunks
