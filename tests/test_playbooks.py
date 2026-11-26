from sherpa import playbooks as pb


def test_library_loads_and_has_content():
    books = pb.load_all()
    assert len(books) >= 8
    for book in books:
        assert book.id and book.title and book.body
        assert book.domain


def test_get_by_id():
    assert pb.get("smb-enumeration") is not None
    assert pb.get("does-not-exist") is None


def test_selection_by_port_and_service():
    hits = pb.select(services=["microsoft-ds"], ports=[445], text="smb shares")
    ids = [h.id for h in hits]
    assert "smb-enumeration" in ids
    assert hits[0].id == "smb-enumeration"


def test_selection_by_keyword_only():
    hits = pb.select(services=[], ports=[], text="I found a hash, how do I crack it")
    assert any(h.id == "password-attacks" for h in hits)


def test_irrelevant_box_may_match_nothing_specific():
    hits = pb.select(services=[], ports=[], text="completely unrelated text zzz")
    assert hits == [] or all(h.matches(services=[], ports=[], text="zzz") == 0
                             for h in hits) is False


def test_no_flags_leak_in_playbooks():
    import re
    flag = re.compile(r"(THM|HTB|flag)\{", re.IGNORECASE)
    for book in pb.load_all():
        assert not flag.search(book.body), f"{book.id} contains a flag-like string"
