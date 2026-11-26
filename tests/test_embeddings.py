from sherpa import embedders
from sherpa.knowledge import Knowledge

VOCAB = ["smb", "share", "web", "upload", "sudo", "root", "hash", "crack"]


def fake_embedder(text: str) -> list[float]:
    low = text.lower()
    return [float(low.count(w)) for w in VOCAB]


def test_pack_unpack_roundtrip():
    vec = [0.1, -2.0, 3.5, 0.0]
    back = embedders.unpack(embedders.pack(vec))
    assert all(abs(a - b) < 1e-6 for a, b in zip(vec, back))


def test_cosine_basics():
    assert embedders.cosine([1, 0], [1, 0]) == 1.0
    assert embedders.cosine([1, 0], [0, 1]) == 0.0
    assert embedders.cosine([], [1]) == 0.0


def test_semantic_search_ranks_by_meaning(tmp_path):
    kb = Knowledge(tmp_path / "kb.db", embedder=fake_embedder)
    kb.ingest("a", "Enumerate the SMB share and read every file.")
    kb.ingest("b", "Escalate to root by abusing a sudo rule.")
    assert kb.has_embeddings()
    hits = kb.search_semantic("how do I read the smb share", k=1)
    assert hits and "SMB" in hits[0].text
    kb.close()


def test_without_embedder_no_vectors_stored(tmp_path):
    kb = Knowledge(tmp_path / "kb.db")
    kb.ingest("a", "Just some text about web uploads.")
    assert kb.has_embeddings() is False
    assert kb.search("web uploads")
    kb.close()


def test_semantic_requires_embedder(tmp_path):
    kb = Knowledge(tmp_path / "kb.db")
    import pytest
    with pytest.raises(ValueError):
        kb.search_semantic("anything")
    kb.close()
