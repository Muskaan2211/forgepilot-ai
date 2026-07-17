from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import math
import re

from app.config import settings
from app.core.cache import cache_get, cache_set
from app.core.telemetry import get_tracer

tracer = get_tracer(__name__)
TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{2,}")
SUPPORTED = {".py", ".ts", ".tsx", ".js", ".jsx", ".md", ".sql", ".yaml", ".yml"}


@dataclass
class Chunk:
    path: str
    text: str
    start_line: int
    score: float = 0.0


class RepositoryRAG:
    """Zero-key hybrid retrieval with a production pgvector upgrade path.

    The local vectorizer uses signed feature hashing so vector search works
    without downloading an embedding model. Docker initializes pgvector so
    provider embeddings can use the same repository-chunk schema later.
    """

    def __init__(self, root: str | None = None) -> None:
        self.root = Path(root or settings.repository_root)

    def _chunk_file(self, path: Path, chunk_lines: int = 45) -> list[Chunk]:
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            return []
        chunks: list[Chunk] = []
        for index in range(0, len(lines), chunk_lines):
            text = "\n".join(lines[index:index + chunk_lines]).strip()
            if text:
                chunks.append(Chunk(str(path.relative_to(self.root)), text, index + 1))
        return chunks

    async def index(self) -> list[Chunk]:
        cache_key = f"rag:index:{self.root.resolve()}"
        cached = await cache_get(cache_key)
        if cached:
            return [Chunk(**item) for item in cached]
        with tracer.start_as_current_span("repository.index") as span:
            chunks: list[Chunk] = []
            if self.root.exists():
                for path in self.root.rglob("*"):
                    if path.is_file() and path.suffix.lower() in SUPPORTED and ".git" not in path.parts:
                        chunks.extend(self._chunk_file(path))
            span.set_attribute("repository.files.chunks", len(chunks))
            span.set_attribute("repository.vector.dimensions", 96)
        await cache_set(cache_key, [chunk.__dict__ for chunk in chunks], ttl=300)
        return chunks

    @staticmethod
    def _tokens(text: str) -> set[str]:
        return {token.lower() for token in TOKEN_RE.findall(text)}

    @classmethod
    def _embedding(cls, text: str, dimensions: int = 96) -> list[float]:
        vector = [0.0] * dimensions
        for token in cls._tokens(text):
            digest = sha256(token.encode()).digest()
            index = int.from_bytes(digest[:2], "big") % dimensions
            sign = 1.0 if digest[2] % 2 == 0 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]

    @staticmethod
    def _cosine(left: list[float], right: list[float]) -> float:
        return sum(a * b for a, b in zip(left, right, strict=True))

    async def retrieve(self, query: str, limit: int = 5) -> list[dict]:
        chunks = await self.index()
        query_tokens = self._tokens(query)
        query_vector = self._embedding(query)
        with tracer.start_as_current_span("repository.hybrid_search") as span:
            for chunk in chunks:
                chunk_tokens = self._tokens(chunk.text)
                overlap = len(query_tokens & chunk_tokens)
                lexical = overlap / max(1.0, math.log(len(chunk_tokens) + 10))
                vector_similarity = max(0.0, self._cosine(query_vector, self._embedding(chunk.text)))
                chunk.score = round((0.55 * lexical) + (0.45 * vector_similarity), 4)
            span.set_attribute("retrieval.candidates", len(chunks))
            span.set_attribute("retrieval.limit", limit)
            span.set_attribute("retrieval.strategy", "hybrid-hashed-vector")
        ranked = sorted(chunks, key=lambda item: item.score, reverse=True)[:limit]
        return [
            {
                "path": item.path,
                "text": item.text,
                "start_line": item.start_line,
                "score": item.score,
                "retrieval": "hybrid-vector",
            }
            for item in ranked
        ]
