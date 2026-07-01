from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ParsedDocument:
    doc_id: str
    file_name: str
    file_type: str
    text: str
    pages: list[dict] = field(default_factory=list)
    tables: list[dict] = field(default_factory=list)


class DocumentParser:
    supported = {"txt", "md", "markdown", "pdf", "docx"}

    def parse(self, path: Path, doc_id: str) -> ParsedDocument:
        suffix = path.suffix.lower().lstrip(".")
        if suffix not in self.supported:
            raise ValueError(f"unsupported file type: {suffix}")
        if suffix in {"txt", "md", "markdown"}:
            text = path.read_text(encoding="utf-8")
        elif suffix == "pdf":
            text = self._parse_pdf(path)
        else:
            text = self._parse_docx(path)
        tables = self._extract_markdown_tables(text)
        pages = [{"page": 1, "text": text}]
        return ParsedDocument(doc_id=doc_id, file_name=path.name, file_type="md" if suffix == "markdown" else suffix, text=text, pages=pages, tables=tables)

    def _parse_pdf(self, path: Path) -> str:
        try:
            import fitz

            with fitz.open(path) as pdf:
                return "\n\n".join(page.get_text("text") for page in pdf)
        except Exception as exc:
            raise ValueError(f"PDF parse failed: {exc}") from exc

    def _parse_docx(self, path: Path) -> str:
        try:
            from docx import Document

            doc = Document(str(path))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n\n".join(paragraphs)
        except Exception as exc:
            raise ValueError(f"DOCX parse failed: {exc}") from exc

    def _extract_markdown_tables(self, text: str) -> list[dict]:
        tables: list[dict] = []
        lines = text.splitlines()
        i = 0
        while i < len(lines):
            if "|" in lines[i] and i + 1 < len(lines) and re.search(r"\|\s*:?-{3,}:?\s*\|", lines[i + 1]):
                start = i
                block = []
                while i < len(lines) and "|" in lines[i]:
                    block.append(lines[i])
                    i += 1
                caption = lines[start - 1].strip("# ").strip() if start > 0 else ""
                tables.append({"caption": caption, "markdown": "\n".join(block), "page": 1})
                continue
            i += 1
        return tables

