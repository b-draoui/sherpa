import sherpa.writeups as w


def test_real_url_decodes_ddg_redirect():
    href = "//duckduckgo.com/l/?uddg=https%3A%2F%2F0xdf.gitlab.io%2Fblue&rut=abc"
    assert w._real_url(href) == "https://0xdf.gitlab.io/blue"


def test_real_url_passthrough():
    assert w._real_url("https://example.com/x") == "https://example.com/x"


def test_search_parses_result_links(monkeypatch):
    html_fixture = (
        '<a class="result__a" href="//duckduckgo.com/l/?uddg='
        'https%3A%2F%2Fa.com%2F1">One</a>'
        '<a class="result__a" href="https://b.com/2">Two</a>'
    )

    class Resp:
        status_code = 200
        text = html_fixture

    monkeypatch.setattr(w.requests, "post", lambda *a, **k: Resp())
    urls = w.search_writeups("blue writeup")
    assert urls == ["https://a.com/1", "https://b.com/2"]


def test_html_to_text_strips_tags_and_scripts():
    page = "<html><script>evil()</script><h1>Title</h1><p>Enumerate SMB on 445.</p></html>"
    text = w.html_to_text(page)
    assert "evil" not in text
    assert "Title" in text and "Enumerate SMB on 445." in text


def test_match_score_counts_services():
    assert w._match_score("open smb and http here", ["smb", "http", "ftp"]) == 2


def test_auto_writeup_picks_best_match_and_redacts(monkeypatch):
    monkeypatch.setattr(w, "search_writeups", lambda q, **k: ["u-weak", "u-strong"])

    def fake_fetch(url, timeout=20):
        if url == "u-weak":
            return "Generic text with nothing relevant here. " * 20
        return ("Run nmap, find smb on 445 and http on 80. "
                "The flag is THM{should_be_removed}. " * 20)

    monkeypatch.setattr(w, "fetch_writeup", fake_fetch)
    out = w.auto_writeup("Blue", ["smb", "http"])
    assert out is not None
    assert out.source == "u-strong"
    assert "THM{" not in out.text          # redacted
    assert "smb" in out.text.lower()


def test_auto_writeup_returns_none_when_all_too_short(monkeypatch):
    monkeypatch.setattr(w, "search_writeups", lambda q, **k: ["u1"])
    monkeypatch.setattr(w, "fetch_writeup", lambda url, timeout=20: "tiny")
    assert w.auto_writeup("Blue", ["smb"]) is None
