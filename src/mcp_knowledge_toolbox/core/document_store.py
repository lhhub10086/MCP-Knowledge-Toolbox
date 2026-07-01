from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def sha1_text(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8", errors="ignore")).hexdigest()


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    collection: str
    chunk_index: int
    section: str
    page: int | None
    text: str
    file_name: str = ""
    score: float = 0.0
    vector_score: float = 0.0
    bm25_score: float = 0.0
    rerank_score: float = 0.0

    def to_result(self, max_text: int = 800) -> dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "doc_id": self.doc_id,
            "file_name": self.file_name,
            "section": self.section,
            "page": self.page,
            "score": round(float(self.score), 4),
            "vector_score": round(float(self.vector_score), 4),
            "bm25_score": round(float(self.bm25_score), 4),
            "rerank_score": round(float(self.rerank_score), 4),
            "text": self.text[:max_text],
        }


class DocumentStore:
    def __init__(self, sqlite_path: Path) -> None:
        self.sqlite_path = sqlite_path
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def init_db(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                create table if not exists documents (
                    doc_id text primary key,
                    collection text not null,
                    file_name text not null,
                    file_path text not null,
                    file_type text not null,
                    file_hash text not null,
                    chunk_count integer not null default 0,
                    created_at text not null,
                    updated_at text not null
                );
                create unique index if not exists idx_documents_hash_collection
                    on documents(collection, file_hash);
                create table if not exists chunks (
                    chunk_id text primary key,
                    doc_id text not null,
                    collection text not null,
                    chunk_index integer not null,
                    section text,
                    page integer,
                    text text not null,
                    text_hash text not null,
                    created_at text not null
                );
                create index if not exists idx_chunks_doc on chunks(doc_id, chunk_index);
                create table if not exists tables (
                    table_id text primary key,
                    doc_id text not null,
                    page integer,
                    caption text,
                    markdown text not null,
                    created_at text not null
                );
                create table if not exists eval_reports (
                    report_id text primary key,
                    collection text not null,
                    report_type text not null,
                    metrics_json text,
                    failure_cases_json text,
                    created_at text not null
                );
                """
            )

    def upsert_document(self, doc: dict[str, Any], chunks: list[Chunk], tables: list[dict[str, Any]] | None = None) -> None:
        stamp = now()
        with self.connect() as conn:
            conn.execute("delete from chunks where doc_id=?", (doc["doc_id"],))
            conn.execute("delete from tables where doc_id=?", (doc["doc_id"],))
            conn.execute(
                """
                insert into documents(doc_id, collection, file_name, file_path, file_type, file_hash, chunk_count, created_at, updated_at)
                values(?,?,?,?,?,?,?,?,?)
                on conflict(doc_id) do update set
                  collection=excluded.collection, file_name=excluded.file_name, file_path=excluded.file_path,
                  file_type=excluded.file_type, file_hash=excluded.file_hash, chunk_count=excluded.chunk_count,
                  updated_at=excluded.updated_at
                """,
                (
                    doc["doc_id"],
                    doc["collection"],
                    doc["file_name"],
                    doc["file_path"],
                    doc["file_type"],
                    doc["file_hash"],
                    len(chunks),
                    stamp,
                    stamp,
                ),
            )
            conn.executemany(
                """
                insert into chunks(chunk_id, doc_id, collection, chunk_index, section, page, text, text_hash, created_at)
                values(?,?,?,?,?,?,?,?,?)
                """,
                [
                    (c.chunk_id, c.doc_id, c.collection, c.chunk_index, c.section, c.page, c.text, sha1_text(c.text), stamp)
                    for c in chunks
                ],
            )
            for table in tables or []:
                conn.execute(
                    "insert into tables(table_id, doc_id, page, caption, markdown, created_at) values(?,?,?,?,?,?)",
                    (table["table_id"], doc["doc_id"], table.get("page"), table.get("caption", ""), table["markdown"], stamp),
                )

    def find_by_hash(self, collection: str, file_hash: str) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute("select * from documents where collection=? and file_hash=?", (collection, file_hash)).fetchone()
            return dict(row) if row else None

    def list_documents(self, collection: str | None = None) -> list[dict[str, Any]]:
        sql = "select * from documents"
        args: tuple[Any, ...] = ()
        if collection:
            sql += " where collection=?"
            args = (collection,)
        sql += " order by created_at desc"
        with self.connect() as conn:
            return [dict(r) for r in conn.execute(sql, args).fetchall()]

    def get_document(self, doc_id: str) -> dict[str, Any] | None:
        with self.connect() as conn:
            row = conn.execute("select * from documents where doc_id=?", (doc_id,)).fetchone()
            return dict(row) if row else None

    def delete_document(self, doc_id: str) -> bool:
        with self.connect() as conn:
            exists = conn.execute("select 1 from documents where doc_id=?", (doc_id,)).fetchone()
            if not exists:
                return False
            conn.execute("delete from chunks where doc_id=?", (doc_id,))
            conn.execute("delete from tables where doc_id=?", (doc_id,))
            conn.execute("delete from documents where doc_id=?", (doc_id,))
            return True

    def chunks(self, collection: str | None = None) -> list[Chunk]:
        sql = """
            select c.*, d.file_name from chunks c join documents d on c.doc_id=d.doc_id
        """
        args: tuple[Any, ...] = ()
        if collection:
            sql += " where c.collection=?"
            args = (collection,)
        sql += " order by c.doc_id, c.chunk_index"
        with self.connect() as conn:
            return [
                Chunk(
                    chunk_id=r["chunk_id"],
                    doc_id=r["doc_id"],
                    collection=r["collection"],
                    chunk_index=r["chunk_index"],
                    section=r["section"] or "unknown",
                    page=r["page"],
                    text=r["text"],
                    file_name=r["file_name"],
                )
                for r in conn.execute(sql, args).fetchall()
            ]

    def get_chunk(self, chunk_id: str) -> Chunk | None:
        with self.connect() as conn:
            r = conn.execute(
                "select c.*, d.file_name from chunks c join documents d on c.doc_id=d.doc_id where c.chunk_id=?",
                (chunk_id,),
            ).fetchone()
            if not r:
                return None
            return Chunk(r["chunk_id"], r["doc_id"], r["collection"], r["chunk_index"], r["section"] or "unknown", r["page"], r["text"], r["file_name"])

    def neighbor_chunks(self, chunk_id: str, window_size: int) -> list[Chunk] | None:
        center = self.get_chunk(chunk_id)
        if not center:
            return None
        with self.connect() as conn:
            rows = conn.execute(
                """
                select c.*, d.file_name from chunks c join documents d on c.doc_id=d.doc_id
                where c.doc_id=? and c.chunk_index between ? and ?
                order by c.chunk_index
                """,
                (center.doc_id, center.chunk_index - window_size, center.chunk_index + window_size),
            ).fetchall()
        return [Chunk(r["chunk_id"], r["doc_id"], r["collection"], r["chunk_index"], r["section"] or "unknown", r["page"], r["text"], r["file_name"]) for r in rows]

    def tables(self, doc_id: str) -> list[dict[str, Any]]:
        with self.connect() as conn:
            return [dict(r) for r in conn.execute("select * from tables where doc_id=?", (doc_id,)).fetchall()]

    def counts(self) -> dict[str, Any]:
        with self.connect() as conn:
            docs = conn.execute("select count(*) from documents").fetchone()[0]
            chunks = conn.execute("select count(*) from chunks").fetchone()[0]
            collections = [r[0] for r in conn.execute("select distinct collection from documents").fetchall()]
        return {"document_count": docs, "chunk_count": chunks, "collections": collections}

    def save_eval_report(self, collection: str, report_type: str, metrics: dict[str, Any], failure_cases: list[dict[str, Any]]) -> None:
        report_id = hashlib.sha1(f"{collection}:{report_type}:{now()}".encode()).hexdigest()[:16]
        with self.connect() as conn:
            conn.execute(
                "insert into eval_reports values(?,?,?,?,?,?)",
                (report_id, collection, report_type, json.dumps(metrics, ensure_ascii=False), json.dumps(failure_cases, ensure_ascii=False), now()),
            )
