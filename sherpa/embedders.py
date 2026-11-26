from __future__ import annotations

import math
from array import array
from typing import Callable

Embedder = Callable[[str], list[float]]

_MODEL = None
_MODEL_NAME = "all-MiniLM-L6-v2"


def pack(vec: list[float]) -> bytes:
    return array("f", vec).tobytes()


def unpack(blob: bytes) -> list[float]:
    a = array("f")
    a.frombytes(blob)
    return list(a)


def cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def default_embedder() -> Embedder:
    global _MODEL
    if _MODEL is None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise ImportError(
                "Semantic search needs the embeddings extra. Install it with:\n"
                "  pip install 'sherpa-ctf[embeddings]'"
            ) from exc
        _MODEL = SentenceTransformer(_MODEL_NAME)

    def embed(text: str) -> list[float]:
        return [float(x) for x in _MODEL.encode(text)]

    return embed
