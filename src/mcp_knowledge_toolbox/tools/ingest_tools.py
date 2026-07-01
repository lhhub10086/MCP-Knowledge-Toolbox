from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Callable

from .admin_tools import ToolboxContext, ensure_allowed, ok_error
from ..core.document_store import sha256_file


def register_ingest_tools(ctx: ToolboxContext) -> dict[str, Callable[..., dict[str, Any]]]:
    def ingest_file(file_path: str, collection: str = "default", force_reindex: bool = False) -> dict[str, Any]:
        path = ctx.settings.path(file_path)
        allowed, reason = ensure_allowed(ctx, path)
        if not allowed:
            return ok_error("path_not_allowed", reason, "put files under configured allowed_paths")
        if not path.exists():
            return ok_error("file_not_found", f"file not found: {file_path}", "please check the file path or allowed_paths setting")
        if not path.is_file():
            return ok_error("invalid_path", f"not a file: {file_path}")
        if path.suffix.lower().lstrip(".") not in ctx.parser.supported:
            return ok_error("unsupported_file_type", f"unsupported file type: {path.suffix}")
        max_mb = int(ctx.settings.security.get("max_file_size_mb", 100))
        if path.stat().st_size > max_mb * 1024 * 1024:
            return ok_error("file_too_large", f"file exceeds {max_mb}MB")
        try:
            file_hash = sha256_file(path)
            existing = ctx.store.find_by_hash(collection, file_hash)
            if existing and not force_reindex:
                return {
                    "status": "success",
                    "doc_id": existing["doc_id"],
                    "file_name": existing["file_name"],
                    "collection": collection,
                    "chunk_count": existing["chunk_count"],
                    "message": "file already indexed",
                }
            doc_id = "doc_" + hashlib.sha1(f"{collection}:{file_hash}".encode()).hexdigest()[:16]
            parsed = ctx.parser.parse(path, doc_id)
            chunks = ctx.chunker.chunk(parsed, collection)
            tables = [
                {"table_id": f"{doc_id}_table_{i:03d}", "page": t.get("page", 1), "caption": t.get("caption", ""), "markdown": t["markdown"]}
                for i, t in enumerate(parsed.tables)
            ]
            ctx.store.upsert_document(
                {
                    "doc_id": doc_id,
                    "collection": collection,
                    "file_name": path.name,
                    "file_path": str(path),
                    "file_type": parsed.file_type,
                    "file_hash": file_hash,
                },
                chunks,
                tables,
            )
            ctx.retriever.rebuild(collection)
            return {"status": "success", "doc_id": doc_id, "file_name": path.name, "collection": collection, "chunk_count": len(chunks), "message": "file indexed successfully"}
        except Exception as exc:
            return ok_error("ingest_failed", str(exc))

    def ingest_folder(folder_path: str, collection: str = "default", recursive: bool = True, file_types: list[str] | None = None) -> dict[str, Any]:
        folder = ctx.settings.path(folder_path)
        allowed, reason = ensure_allowed(ctx, folder)
        if not allowed:
            return ok_error("path_not_allowed", reason)
        if not folder.exists() or not folder.is_dir():
            return ok_error("folder_not_found", f"folder not found: {folder_path}")
        types = {t.lower().lstrip(".") for t in (file_types or ["pdf", "md", "txt", "docx"])}
        paths = [p for p in (folder.rglob("*") if recursive else folder.glob("*")) if p.is_file() and p.suffix.lower().lstrip(".") in types]
        failed = []
        success = 0
        chunks = 0
        for p in paths:
            result = ingest_file(str(p), collection, False)
            if result.get("status") == "success":
                success += 1
                chunks += int(result.get("chunk_count", 0))
            else:
                failed.append({"file": str(p), "reason": result.get("message", "unknown")})
        ctx.retriever.rebuild(collection)
        return {"status": "success", "collection": collection, "file_count": len(paths), "success_count": success, "failed_count": len(failed), "failed_files": failed, "chunks": chunks}

    return {"ingest_file": ingest_file, "ingest_folder": ingest_folder}

