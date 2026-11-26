from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path

from . import embedders
from .config import STATE_DIR

DB_PATH = STATE_DIR / "knowledge.db"


_FLAG = re.compile(r"(?i)\b(?:THM|HTB|FLAG|USER|ROOT)\{[^}\n]{0,200}\}")
_HASH = re.compile(r"\b[a-fA-F0-9]{32,64}\b")
_CRED = re.compile(r"(?i)\b(password|passwd|pass|pwd|secret|token)\b\s*[:=]\s*\S+")


def redact(text: str) -> str:
    text = _FLAG.sub("[redacted-flag]", text)
    text = _HASH.sub("[redacted-hash]", text)
    text = _CRED.sub(lambda m: f"{m.group(1)}: [redacted-cred]", text)
    return text


def _chunk(text: str, size: int = 700) -> list[str]:
    chunks: list[str] = []
    buf = ""
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        if len(buf) + len(para) + 1 > size and buf:
            chunks.append(buf)
            buf = para
        else:
            buf = f"{buf}\n{para}" if buf else para
    if buf:
        chunks.append(buf)
    return chunks


@dataclass
class Hit:
    source: str
    text: str


class Knowledge:
    def __init__(self, path: Path = DB_PATH, embedder=None):
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.fts = self._has_fts5()
        self.embedder = embedder
        self._init_schema()

    def _has_fts5(self) -> bool:
        try:
            self.conn.execute("CREATE VIRTUAL TABLE temp.__fts_probe USING fts5(x)")
            self.conn.execute("DROP TABLE temp.__fts_probe")
            return True
        except sqlite3.OperationalError:
            return False

    def _init_schema(self) -> None:
        if self.fts:
            self.conn.execute(
                "CREATE VIRTUAL TABLE IF NOT EXISTS chunks "
                "USING fts5(source, body)"
            )
        else:
            self.conn.execute(
                "CREATE TABLE IF NOT EXISTS chunks "
                "(source TEXT, body TEXT)"
            )
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS embeddings (chunk_id INTEGER PRIMARY KEY, vec BLOB)"
        )
        self.conn.commit()

    def ingest(self, source: str, text: str) -> int:
        chunks = _chunk(redact(text))
        for chunk in chunks:
            cur = self.conn.execute(
                "INSERT INTO chunks (source, body) VALUES (?, ?)", (source, chunk)
            )
            if self.embedder is not None:
                vec = embedders.pack(self.embedder(chunk))
                self.conn.execute(
                    "INSERT OR REPLACE INTO embeddings (chunk_id, vec) VALUES (?, ?)",
                    (cur.lastrowid, vec),
                )
        self.conn.commit()
        return len(chunks)

    def has_embeddings(self) -> bool:
        return self.conn.execute("SELECT COUNT(*) FROM embeddings").fetchone()[0] > 0

    def search_semantic(self, query: str, k: int = 5) -> list[Hit]:
        if self.embedder is None:
            raise ValueError("search_semantic needs an embedder on this Knowledge.")
        qv = self.embedder(query)
        rows = self.conn.execute(
            "SELECT c.source, c.body, e.vec FROM embeddings e "
            "JOIN chunks c ON c.rowid = e.chunk_id"
        ).fetchall()
        scored = [
            (embedders.cosine(qv, embedders.unpack(vec)), source, body)
            for source, body, vec in rows
        ]
        scored.sort(key=lambda x: x[0], reverse=True)
        return [Hit(source=s, text=b) for score, s, b in scored[:k] if score > 0]

    def search(self, query: str, k: int = 5) -> list[Hit]:
        words = [w for w in re.findall(r"[A-Za-z0-9]+", query) if len(w) >= 3]
        if not words:
            return []
        if self.fts:
            match = " OR ".join(words)
            rows = self.conn.execute(
                "SELECT source, body FROM chunks WHERE chunks MATCH ? "
                "ORDER BY rank LIMIT ?",
                (match, k),
            ).fetchall()
        else:
            like = " OR ".join(["body LIKE ?"] * len(words))
            params = [f"%{w}%" for w in words] + [k]
            rows = self.conn.execute(
                f"SELECT source, body FROM chunks WHERE {like} LIMIT ?", params
            ).fetchall()
        return [Hit(source=r[0], text=r[1]) for r in rows]

    def count(self) -> int:
        return self.conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]

    def close(self) -> None:
        self.conn.close()


def grounding_for(query: str, k: int = 4) -> str:
    if not DB_PATH.is_file():
        return ""
    kb = Knowledge()
    try:
        hits: list[Hit] = []
        if kb.has_embeddings():
            try:
                kb.embedder = embedders.default_embedder()
                hits = kb.search_semantic(query, k)
            except Exception:
                hits = []
        if not hits:
            hits = kb.search(query, k)
    finally:
        kb.close()
    if not hits:
        return ""
    return "\n\n".join(f"[{h.source}] {h.text}" for h in hits)
