from __future__ import annotations

import re
from .document_store import Chunk
from .parser import ParsedDocument


class TextChunker:
    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 120) -> None:
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(self, doc: ParsedDocument, collection: str) -> list[Chunk]:
        sections = self._sections(doc.text)
        chunks: list[Chunk] = []
        idx = 0
        for section, text in sections:
            start = 0
            clean = re.sub(r"\s+", " ", text).strip()
            if not clean:
                continue
            while start < len(clean):
                part = clean[start : start + self.chunk_size].strip()
                if part:
                    chunks.append(Chunk(f"{doc.doc_id}_chunk_{idx:04d}", doc.doc_id, collection, idx, section, 1, part, doc.file_name))
                    idx += 1
                if start + self.chunk_size >= len(clean):
                    break
                start += max(1, self.chunk_size - self.chunk_overlap)
        return chunks

    def _sections(self, text: str) -> list[tuple[str, str]]:
        current = "unknown"
        buf: list[str] = []
        out: list[tuple[str, str]] = []
        for line in text.splitlines():
            if line.strip().startswith("#"):
                if buf:
                    out.append((current, "\n".join(buf)))
                    buf = []
                current = line.strip("# ").strip() or "unknown"
            else:
                buf.append(line)
        if buf:
            out.append((current, "\n".join(buf)))
        return out or [("unknown", text)]

